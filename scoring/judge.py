"""Visual score: two judge models score the results of a set against the reference, from images of renders.

A set is run n of each tool for one task. Its delivered results get labels A, B, C in a random
order, recorded in order.json, and every rotation of that order is judged once by each judge.
"""
import json
import random
import shutil
import subprocess
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from scoring import render

ROOT = Path(__file__).resolve().parent.parent
PROMPT = Path(__file__).with_name("judge-prompt.md")
CRITERIA = ["completeness", "shape_and_layout", "materials_and_finish", "clean_geometry"]
JUDGES = {"astra": "gpt-6-astra", "fable": "claude-fable-5-2"}
JUDGE_NAMES = {"astra": "GPT-6 Astra", "fable": "Claude Fable 5.2"}
CELL, COLS = 640, 4
VIEW_NAMES = {"reference": "perspective", "low_side": "low side"}


class JudgeError(Exception):
    pass


def delivered(run_dir):
    f = run_dir / "score.json" if run_dir else None
    return bool(f and f.exists() and json.loads(f.read_text())["delivery"]["delivered"])


def sets(stamp, tools):
    """{(task, n): {tool: run folder or None}} of a runs folder."""
    keys = {(d.parent.parent.name, int(d.name)) for d in stamp.glob("*/*/*")
            if d.is_dir() and d.name.isdigit() and d.parent.name in tools}
    return {(task, n): {tool: (stamp / task / tool / str(n)) if (stamp / task / tool / str(n)).is_dir() else None
                        for tool in tools} for task, n in sorted(keys)}


def make_image(label, folder, path):
    """The seven judge views of one model in a grid, each view named, and the label in the last cell."""
    views = render.JUDGE_VIEWS
    rows = -(-(len(views) + 1) // COLS)
    img = Image.new("RGB", (COLS * CELL, rows * CELL), "white")
    draw = ImageDraw.Draw(img)
    for j, v in enumerate(views):
        x, y = (j % COLS) * CELL, (j // COLS) * CELL
        img.paste(Image.open(folder / f"{v}.png").convert("RGB").resize((CELL - 4, CELL - 4), Image.LANCZOS), (x, y))
        draw.text((x + 14, y + 10), VIEW_NAMES.get(v, v), fill="black", font=ImageFont.load_default(28))
    j = len(views)
    draw.text(((j % COLS) * CELL + CELL // 2, (j // COLS) * CELL + CELL // 2), label, fill="black",
              font=ImageFont.load_default(90 if len(label) == 1 else 60), anchor="mm")
    img.save(path)


def schema(labels):
    item = {"type": "object", "additionalProperties": False, "required": ["label", *CRITERIA, "reason"],
            "properties": {"label": {"type": "string", "enum": labels},
                           **{c: {"type": "integer", "minimum": 0, "maximum": 4} for c in CRITERIA},
                           "reason": {"type": "string"}}}
    return {"type": "object", "additionalProperties": False, "required": ["results"],
            "properties": {"results": {"type": "array", "minItems": len(labels), "maxItems": len(labels), "items": item}}}


def ask_astra(prompt, work, sch):
    (work / "schema.json").write_text(json.dumps(sch))
    cmd = [shutil.which("codex"), "exec", "-m", JUDGES["astra"], "-c", 'model_reasoning_effort="low"',
           "--sandbox", "read-only", "--skip-git-repo-check", "--ephemeral",
           "--output-schema", "schema.json", "-o", "answer.json", "-"]
    p = subprocess.run(cmd, input=prompt, text=True, encoding="utf-8", capture_output=True, cwd=work, timeout=900)
    if p.returncode or not (work / "answer.json").exists():
        raise JudgeError(f"codex exit {p.returncode}: {(p.stderr or p.stdout)[-1500:]}")
    return json.loads((work / "answer.json").read_text(encoding="utf-8")), JUDGES["astra"]


def ask_fable(prompt, work, sch):
    cmd = [shutil.which("claude"), "-p", "--model", JUDGES["fable"], "--safe-mode", "--strict-mcp-config",
           "--tools", "Read", "--allowedTools", "Read", "--no-session-persistence",
           "--output-format", "json", "--json-schema", json.dumps(sch)]
    p = subprocess.run(cmd, input=prompt, text=True, encoding="utf-8", capture_output=True, cwd=work, timeout=900)
    try:
        out = json.loads(p.stdout)
    except json.JSONDecodeError:
        raise JudgeError(f"claude exit {p.returncode}: {(p.stderr or p.stdout)[-1500:]}")
    if p.returncode or out.get("is_error"):
        raise JudgeError(f"claude exit {p.returncode}: {str(out.get('result'))[-1500:]}")
    answer = out.get("structured_output")
    if answer is None:
        text = out.get("result", "")
        answer = json.loads(text[text.index("{"):text.rindex("}") + 1])
    return answer, ",".join(out.get("modelUsage", {})) or JUDGES["fable"]


ASK = {"astra": ask_astra, "fable": ask_fable}


def check_answer(answer, labels):
    rows = answer.get("results", [])
    if sorted(str(r.get("label")) for r in rows) != labels:
        raise JudgeError(f"answer does not score each of {labels} once: {answer}")
    for r in rows:
        if not all(isinstance(r.get(c), int) and 0 <= r[c] <= 4 for c in CRITERIA):
            raise JudgeError(f"score outside 0-4: {r}")
    return sorted(rows, key=lambda r: r["label"])


def call(job):
    """One judge call on one rotation of a set. Writes <judge>-r<k>.json in the set folder."""
    set_dir, judge, k, key = job
    labels = sorted(key)
    files = ", ".join(f"{lab}.png" for lab in labels[:-1]) + f" and {labels[-1]}.png"
    prompt = PROMPT.read_text(encoding="utf-8").replace("{labels}", ", ".join(labels)).replace("{files}", files)
    with tempfile.TemporaryDirectory() as tmp:  # the judge sees only the images
        work = Path(tmp)
        for name in ["reference", *labels]:
            shutil.copyfile(set_dir / f"r{k}" / f"{name}.png", work / f"{name}.png")
        started = time.time()
        answer, model = ASK[judge](prompt, work, schema(labels))
    results = check_answer(answer, labels)
    out = {"judge": judge, "model": model, "rotation": k, "key": key, "seconds": round(time.time() - started),
           "results": [{**r, "tool": key[r["label"]]} for r in results]}
    (set_dir / f"{judge}-r{k}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


def prepare(stamp, task, n, row, judges):
    """Order, images and the calls still to make for one set."""
    order = [tool for tool, d in row.items() if delivered(d)]
    set_dir = stamp / "judge" / task / str(n)
    set_dir.mkdir(parents=True, exist_ok=True)
    order_file = set_dir / "order.json"
    old = json.loads(order_file.read_text()) if order_file.exists() else None
    if old and sorted(old) == sorted(order):
        order = old
    else:
        for f in set_dir.glob("*-r*.*"):
            f.unlink()
        for d in set_dir.glob("r[0-9]*"):
            shutil.rmtree(d)
        order = random.sample(order, len(order))
        order_file.write_text(json.dumps(order))
    jobs = []
    for k in range(len(order)):
        rot = order[k:] + order[:k]
        key = dict(zip("ABCDEFGH", rot))
        images = set_dir / f"r{k}"
        if not all((images / f"{name}.png").exists() for name in ["reference", *key]):
            ref = stamp / "reference" / task
            if not (ref / "reference.png").exists():
                raise SystemExit(f"no reference renders in {ref}: run python bench.py score first")
            images.mkdir(exist_ok=True)
            make_image("Reference", ref, images / "reference.png")
            for lab, t in key.items():
                make_image(lab, row[t] / "judge", images / f"{lab}.png")
        jobs += [(set_dir, judge, k, key) for judge in judges if not (set_dir / f"{judge}-r{k}.json").exists()]
    return set_dir, jobs


def collect(set_dir, row):
    """Write visual.json into each delivered run of the set: each judge's mean per criterion and its score, the mean of
    the criteria, and the visual score, the mean of both judges' scores."""
    calls = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(set_dir.glob("*-r*.json"))]
    for tool, run_dir in row.items():
        if not delivered(run_dir):
            continue
        per_judge = {}
        for c in calls:
            r = next(x for x in c["results"] if x["tool"] == tool)
            per_judge.setdefault(c["judge"], []).append({**r, "rotation": c["rotation"], "model": c["model"]})
        judges = {}
        for j, rs in per_judge.items():
            means = {c: round(sum(r[c] for r in rs) / len(rs), 3) for c in CRITERIA}
            judges[j] = {**means, "score": round(sum(means.values()) / len(means), 3), "calls": len(rs),
                         "model": rs[0]["model"], "reasons": [f"{r['label']} r{r['rotation']}: {r['reason']}" for r in rs]}
        scores = [v["score"] for v in judges.values()]
        out = {"score": round(sum(scores) / len(scores), 3) if scores else None, "judges": judges}
        (run_dir / "visual.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
        print(f"  {set_dir.parent.parent.parent.name} {set_dir.parent.name} {set_dir.name} {tool}: visual {out['score']}",
              ", ".join(f"{j} {v['score']} ({v['calls']} calls)" for j, v in judges.items()))


def judge_all(stamps, tools, parallel=2, judges=("astra", "fable")):
    prepared, jobs = [], []
    for stamp in stamps:
        for (task, n), row in sets(stamp, tools).items():
            set_dir, set_jobs = prepare(stamp, task, n, row, judges)
            prepared.append((set_dir, row))
            jobs += set_jobs
    print(f"{len(jobs)} judge calls to make", flush=True)
    stop, errors = threading.Event(), []

    def one(job):
        if stop.is_set():
            return
        try:
            out = call(job)
            print(f"{job[0].parent.parent.parent.name} {job[0].parent.name} {job[0].name} {job[1]} r{job[2]}: "
                  + ", ".join(f"{r['label']} {sum(r[c] for c in CRITERIA) / len(CRITERIA):.2f}" for r in out["results"]), flush=True)
        except (JudgeError, subprocess.TimeoutExpired, ValueError) as e:
            stop.set()  # a failure or usage limit stops all calls, no retries
            errors.append(f"{job[0]} {job[1]} r{job[2]}: {e}")

    # Alternate the judges, so parallel calls go to different services
    jobs.sort(key=lambda j: (j[2], str(j[0]), j[1]))
    with ThreadPoolExecutor(max(1, parallel)) as pool:
        list(pool.map(one, jobs))
    for set_dir, row in prepared:
        collect(set_dir, row)
    if errors:
        raise SystemExit("judge stopped:\n" + "\n".join(errors))
