"""Report: results.md, the README results table, the summary card, the overview grid and turntable GIFs."""
import json
import random
import re
import tempfile
from pathlib import Path
from statistics import mean

from PIL import Image, ImageDraw, ImageFont

from scoring import judge, render, tasks as task_data

ROOT = Path(__file__).resolve().parent.parent
MARGIN = {"f025": 0.05}  # on par: within this of the best tool's mean
BOOT = 10_000  # resamples for the interval
COLORS = ["#257de0", "#f47230", "#00b894"]  # one per tool, in the order of TOOLS
INK, INK2, GRID = "#191919", "#666666", "#e4e4e4"
CODE = {".py", ".moon", ".js", ".mjs", ".cjs", ".ts"}
START, END = "<!-- results:start -->", "<!-- results:end -->"
KINDS = {"drawing": "drawings", "scan": "3D scan", "photos": "photos"}  # input kinds in the order shown
TURN_SIZE, TURN_HEAD = 300, 30  # turntable panel and its header line, in pixels


def font(size):
    return ImageFont.load_default(size)


def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def lines_of_code(run_dir):
    files = run_dir / "files"
    if not files.exists():
        return None
    return sum(sum(1 for line in f.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip())
               for f in files.rglob("*") if f.suffix in CODE and "node_modules" not in f.parts and "input" not in f.parts)


def load(stamps, tools):
    runs, unjudged = [], []
    for stamp in stamps:
        for (task, n), row in judge.sets(stamp, tools).items():
            rotations = sum(judge.delivered(d) for d in row.values())
            for tool, d in row.items():
                if d is None:  # this tool did not run in this folder
                    continue
                rec, score = read(d / "run.json"), read(d / "score.json")
                if not rec:
                    raise SystemExit(f"{d}: no run.json, the run did not end. Delete the folder and run it again")
                if not score:
                    raise SystemExit(f"{d}: no score.json, run python bench.py score first")
                ok = score["delivery"]["delivered"]
                vis = (read(d / "visual.json") if ok else None) or {}
                # Judged by each judge in every rotation of the set, or no visual score
                full = all(vis.get("judges", {}).get(j, {}).get("calls") == rotations for j in judge.JUDGES)
                if ok and not full:
                    unjudged.append(d)
                runs.append({
                    "stamp": stamp.name, "task": task, "tool": tool, "n": n, "dir": d, "run": rec, "delivered": ok,
                    "why": "" if ok else score["delivery"].get("reason", ""),
                    "shape": score["shape"] if ok else None,
                    "f025": score["shape"]["f"]["0.25%"] if ok else 0.0,
                    "f1": score["shape"]["f"]["1%"] if ok else 0.0,
                    "visual": (vis.get("score") if full else None) if ok else 0.0,
                    "judges": vis.get("judges", {}),
                })
    if not runs:
        raise SystemExit("no runs in " + ", ".join(map(str, stamps)))
    # discarded runs whose slot has not been run again yet
    discarded = sorted(p for stamp in stamps for p in stamp.glob("*/*/*.discarded*")
                       if not (p.parent / p.name.split(".")[0] / "run.json").exists())
    if discarded:
        print("Discarded runs, not counted. Run them fresh with python bench.py run --redo <runs folder>:",
              *discarded, sep="\n  ")
    if unjudged:
        print("Delivered runs not fully judged, so their tools get no visual score. Run python bench.py judge:",
              *unjudged, sep="\n  ")
    settings = {(r["run"].get("model"), r["run"].get("effort"), r["run"].get("minutes")) for r in runs}
    if len(settings) > 1:
        raise SystemExit(f"the runs mix models, efforts or time limits: {sorted(map(str, settings))}. "
                         "Pass the runs folders of one setting.")
    return runs, settings.pop()


def per_task(runs, tool, key, tasks):
    """The tool's values of key for each object it ran, by object."""
    out = {t: [r[key] for r in runs if r["tool"] == tool and r["task"] == t] for t in tasks}
    return {t: v for t, v in out.items() if v}


def summary(runs, tool, key, tasks):
    """Mean over the objects of each object's mean over its runs, so every object counts the same, and a
    95 % interval of it from resampling each object's runs (bootstrap). None if a score is missing.
    The interval is None with one run of an object."""
    per = per_task(runs, tool, key, tasks)
    if not per or any(v is None for vals in per.values() for v in vals):
        return None
    m = mean(mean(v) for v in per.values())
    if min(len(v) for v in per.values()) < 2:
        return m, None, None
    rng = random.Random(0)
    boots = sorted(mean(mean(rng.choices(v, k=len(v))) for v in per.values()) for _ in range(BOOT))
    return m, boots[int(0.025 * BOOT)], boots[int(0.975 * BOOT) - 1]


def per_set(runs, tool, tasks, field):
    """Sum over the objects of the mean of a run.json field: what one run of every object takes."""
    per = {t: [r["run"].get(field) for r in runs if r["tool"] == tool and r["task"] == t] for t in tasks}
    if any(not v or None in v for v in per.values()):
        return None
    return sum(mean(v) for v in per.values())


def stats(runs, tools, tasks):
    out = {}
    for tool in tools:
        mine = [r for r in runs if r["tool"] == tool]
        sec = per_set(runs, tool, tasks, "seconds")
        out[tool] = {"delivered": sum(r["delivered"] for r in mine), "n": len(mine),
                     "f025": summary(runs, tool, "f025", tasks), "visual": summary(runs, tool, "visual", tasks),
                     "minutes": sec / 60 if sec is not None else None, "cost": per_set(runs, tool, tasks, "cost_usd")}
    for key in MARGIN:
        # On par needs the score of every tool
        best = max(s[key][0] for s in out.values()) if all(s[key] for s in out.values()) else None
        for s in out.values():
            s[key + "_par"] = bool(s[key] and best is not None and best - s[key][0] <= MARGIN[key] + 1e-9)
    return out


def median_run(runs, tool, task):
    mine = sorted((r for r in runs if r["tool"] == tool and r["task"] == task), key=lambda r: r["f025"])
    return mine[(len(mine) - 1) // 2] if mine else None


def tool_name(tools, tool):
    return tools[tool].removeprefix("the ")


def model_name(model):
    m = re.fullmatch(r"claude-([a-z]+)-(\d+)-(\d+)", model or "")
    return f"Claude {m[1].title()} {m[2]}.{m[3]}" if m else (model or "an unrecorded model")


def plural(n, word):
    return f"{n} {word}" + ("" if n == 1 else "s")


def agent_line(setting, tasks, runs):
    model, effort, minutes = setting
    ran = {r["tool"] for r in runs}
    repeats = max(sum(1 for r in runs if r["task"] == t and r["tool"] == tool) for t in tasks for tool in ran)
    time = plural(int(minutes // 60), "hour") if minutes and minutes % 60 == 0 else plural(int(minutes or 0), "minute")
    return (f"Agent: Claude Code with {model_name(model)} at {effort} effort. {plural(len(tasks), 'object')}, "
            f"{plural(repeats, 'run')} per tool and object, at most {time} per run.")


def fmt_minutes(v):
    return "–" if v is None else f"{v:.0f} min"


def fmt_dollars(v):
    return "–" if v is None else f"${v:.2f}"


def fmt(s, key):
    if not s[key]:
        return "–"
    m, lo, hi = s[key]
    text = f"{m:.2f}"
    return (f"**{text}**" if s.get(key + "_par") else text) + ("" if lo is None else f" ({lo:.2f}–{hi:.2f})")


def summary_table(st, tools, tasks):
    rows = ["| Tool | Delivered | Shape: F-score at 0.25 % | Visual: judge score 0–4 | Time | Cost |",
            "|---|---|---|---|---|---|"]
    rows += [f"| {tool_name(tools, t)} | {s['delivered']}/{s['n']} | {fmt(s, 'f025')} | {fmt(s, 'visual')} | "
             f"{fmt_minutes(s['minutes'])} | {fmt_dollars(s['cost'])} |" for t, s in st.items()]
    n = len(tasks)
    rows += ["", f"Mean over the {n} objects, each the mean of its runs. In brackets: a 95 % interval from the "
                 "variation between runs (bootstrap), a rough guide with few runs. "
                 "Bold: within 0.05 F-score of the best tool. "
                 f"Time and cost: one run of each of the {n} objects, cost at API prices."]
    return "\n".join(rows)


VERSION_NAMES = {"claude-code": "Claude Code", "blender": "Blender", "moon": "moon CLI", "moon-launcher": "moon launcher", "three": "three.js",
                 "node": "Node.js", "python": "Python", "numpy": "NumPy", "pillow": "Pillow", "chrome": "Chrome"}


def versions_line(runs):
    """The versions recorded with the runs. More than one version of something shows as a list."""
    seen = {}
    for r in runs:
        versions = dict(r["run"].get("versions") or {})
        old = re.fullmatch(r"(\S+) build (\S+)", versions.get("moon", ""))
        if old and "moon-launcher" not in versions:  # recorded before the runtime version was: launcher and build
            versions["moon"], versions["moon-launcher"] = f"build {old[2]}", old[1]
        for k, v in versions.items():
            if k != "image":
                seen.setdefault(k, set()).add(v)
    keys = [k for k in VERSION_NAMES if k in seen] + sorted(k for k in seen if k not in VERSION_NAMES)
    return "Versions: " + ", ".join(f"{VERSION_NAMES.get(k, k)} {' and '.join(sorted(seen[k]))}" for k in keys) + "."


def num(v, d=2):
    return "–" if v is None else f"{v:.{d}f}"


def results_md(runs, st, tools, tasks, setting, stamps):
    out = ["# Results", "", agent_line(setting, tasks, runs), "",
           "Runs: " + ", ".join(f"`{s.name}`" for s in stamps), "", versions_line(runs), "",
           summary_table(st, tools, tasks), "", "## Per object", "",
           "Mean over the runs of each tool and object, with the lowest and the highest run in brackets.", "",
           "| Object | Tool | Delivered | F-score at 0.25 % | F-score at 1 % | Judge score | Time | Cost |",
           "|---|---|---|---|---|---|---|---|"]

    def spread(vals):
        if not vals or None in vals:
            return "–"
        return f"{mean(vals):.2f}" + (f" ({min(vals):.2f}–{max(vals):.2f})" if len(vals) > 1 else "")

    for t in tasks:
        for tool in tools:
            mine = [r for r in runs if r["tool"] == tool and r["task"] == t]
            if not mine:
                continue
            sec = [r["run"].get("seconds") for r in mine]
            cost = [r["run"].get("cost_usd") for r in mine]
            out.append(f"| {t} | {tool_name(tools, tool)} | {sum(r['delivered'] for r in mine)}/{len(mine)} | "
                       f"{spread([r['f025'] for r in mine])} | {spread([r['f1'] for r in mine])} | "
                       f"{spread([r['visual'] for r in mine])} | "
                       f"{fmt_minutes(None if None in sec else mean(sec) / 60)} | "
                       f"{fmt_dollars(None if None in cost else mean(cost))} |")
    def table(title, text, cols, row):
        out.extend(["", f"### {title}", "", *text, "", "| Object | Tool | Run | " + " | ".join(cols) + " |",
                    "|" + "---|" * (len(cols) + 3)])
        out.extend(f"| {r['task']} | {tool_name(tools, r['tool'])} | {r['stamp']}/{r['n']} | " + " | ".join(row(r)) + " |"
                   for r in runs)

    def shape_row(r):
        f = (r["shape"] or {}).get("f", {"0.25%": 0.0, "0.5%": 0.0, "1%": 0.0, "2%": 0.0})
        return ["yes" if r["delivered"] else f"no ({r['why']})", *(num(f.get(k)) for k in ("0.25%", "0.5%", "1%", "2%"))]

    def judge_row(r):
        js = r["judges"]
        crit = [num(sum(j[c] for j in js.values()) / len(js) if js else None) for c in judge.CRITERIA]
        return [*crit, *(num(js[j]["score"] if j in js else None) for j in judge.JUDGE_NAMES), num(r["visual"])]

    def run_row(r):
        rec = r["run"]
        return [num(rec["seconds"] / 60 if rec.get("seconds") else None, 0), num(rec.get("cost_usd")),
                str(lines_of_code(r["dir"]) if r["dir"] else None).replace("None", "–")]

    out += ["", "## All runs", "", "One row per run in each table. Each table holds what one stage of `bench.py` measured."]
    table("Shape score: `bench.py score`",
          ["No AI is involved. Delivered: `result.glb` exists, loads and has at least one triangle. "
           "F-score of the visible surface at a tolerance of 0.25, 0.5, 1 and 2 % of the reference's diagonal, "
           "after fitting the position. From each run's `score.json`."],
          ["Delivered", "F 0.25 %", "F 0.5 %", "F 1 %", "F 2 %"], shape_row)
    names = list(judge.JUDGE_NAMES.values())
    table("Visual score: `bench.py judge`",
          ["Each judge gives every result a score from 0 to 4 on each of the four criteria, "
           "three times, once with each label. The criteria columns are the means of both judges. "
           f"The {names[0]} and {names[1]} columns are each judge's score, the mean of its four criteria, and the visual score is "
           "the mean of both. From each run's `visual.json`, with every answer and its reason in "
           "`judge/<task>/<n>/` of the runs folder."],
          ["Completeness", "Shape and layout", "Materials and finish", "Clean geometry",
           *(f"Score: {v}" for v in names), "Visual score"], judge_row)
    pairs = [(r["judges"]["astra"]["score"], r["judges"]["fable"]["score"]) for r in runs
             if {"astra", "fable"} <= set(r["judges"])]
    if pairs:
        from scipy.stats import spearmanr
        mad = sum(abs(a - b) for a, b in pairs) / len(pairs)
        a, b = zip(*pairs)
        rho = f"{spearmanr(a, b).statistic:.2f}" if len(pairs) > 2 and len(set(a)) > 1 and len(set(b)) > 1 else "not defined"
        out += ["", f"How well the judges agree, over {len(pairs)} judged results: mean absolute difference of their "
                    f"scores {mad:.2f}, Spearman rank correlation {rho}. Undelivered runs are not judged and score 0."]
    table("Run: `bench.py run`",
          ["Time in minutes, cost in US dollars at API prices, from each run's `run.json`. "
           "Lines of code written by the agent, counted in its files."],
          ["Time", "Cost", "Lines of code"], run_row)
    return "\n".join(out) + "\n"


def fill_readme(readme, st, tools, tasks, setting, runs):
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise SystemExit(f"{readme}: no {START} and {END} markers")
    block = "\n".join([START, "", "![Summary card](results/card.png)", "", summary_table(st, tools, tasks), "",
                       agent_line(setting, tasks, runs), "", versions_line(runs), "", END])
    head, rest = text.split(START, 1)
    readme.write_text(head + block + rest.split(END, 1)[1], encoding="utf-8")


CARD_TASKS = ["villa", "motorcycle-wheel", "office-chair"]  # shown on the card, one per input kind
# parts of drawing sheets shown on the card, so the drawing is recognisable at its size: file, crop as fractions
CARD_CROPS = {"villa": [("elevations.png", (0.03, 0.04, 0.60, 0.46)), ("ground-floor.png", (0.08, 0.10, 0.92, 0.90))]}


def card_input(runs, task, size):
    """The input tile of the card: the CARD_CROPS of the task stacked on a sheet, else the input tile."""
    crops = CARD_CROPS.get(task)
    if not crops:
        return input_tile(runs, task, size)
    pad = size // 16
    parts = []
    for name, (l, t, rt, b) in crops:
        im = Image.open(task_data.TASKS / task / "input" / name).convert("RGB")
        im = im.crop((round(l * im.width), round(t * im.height), round(rt * im.width), round(b * im.height)))
        parts.append(im.resize((size - 2 * pad, max(1, round(im.height * (size - 2 * pad) / im.width))), Image.LANCZOS))
    tile = Image.new("RGB", (size, size), "white")
    y = (size - sum(p.height for p in parts) - pad * (len(parts) - 1)) // 2
    for p in parts:
        tile.paste(p, (pad, y))
        y += p.height + pad
    return tile


def rotated_text(text, size, fill):
    """Text reading bottom to top."""
    f = font(size)
    w = round(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f))
    im = Image.new("RGBA", (w + 4, round(size * 1.4)), (255, 255, 255, 0))
    ImageDraw.Draw(im).text((2, im.height // 2), text, fill=fill, font=f, anchor="lm")
    return im.rotate(90, expand=True)


def card(st, tools, setting, tasks, runs, path):
    """Summary card for social media, 1200 x 675, drawn at twice the size. Left: an input and the three results
    for each input kind. Right: the shape score per object, a dot for each tool's mean of its runs and a line
    from its lowest to its highest run. Below: the means over the objects."""
    k = 2
    W, H = 1200 * k, 675 * k
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    color = {tool: COLORS[i % len(COLORS)] for i, tool in enumerate(tools)}
    d.text((40 * k, 26 * k), "AGENTIC 3D MODELING BENCH", fill=INK2, font=font(17 * k))
    d.text((W - 40 * k, 26 * k), "github.com/moonomat/agentic-3d-modeling-bench", fill=INK2, font=font(17 * k), anchor="ra")
    d.text((40 * k, 50 * k), "One AI agent, three 3D tools: the results come out on par", fill=INK, font=font(36 * k))
    d.text((40 * k, 100 * k), f"Claude Code builds {len(tasks)} objects from drawings, 3D scans and photos, "
           f"in {', '.join(tool_name(tools, t) for t in list(tools)[:-1])} and {tool_name(tools, list(tools)[-1])}.",
           fill=INK2, font=font(19 * k))

    # left: input and results
    tile, gap, x0, y0 = 112 * k, 6 * k, 66 * k, 160 * k
    xs = [x0] + [x0 + tile + 12 * k + j * (tile + gap) for j in range(len(tools))]
    d.text((xs[0] + tile // 2, y0), "Input", fill=INK, font=font(16 * k), anchor="mm")
    for j, tool in enumerate(tools, 1):
        d.text((xs[j] + tile // 2, y0), tool_name(tools, tool), fill=INK, font=font(16 * k), anchor="mm")
        d.rectangle((xs[j], y0 + 11 * k, xs[j] + tile, y0 + 14 * k), fill=color[tool])
    shown = [t for t in CARD_TASKS if t in tasks]
    for kind in KINDS:  # an object of each kind missing from CARD_TASKS
        if not any(task_data.info(t)["kind"] == kind for t in shown):
            shown += [t for t in tasks if task_data.info(t)["kind"] == kind][:1]
    shown.sort(key=lambda t: list(KINDS).index(task_data.info(t)["kind"]) if task_data.info(t)["kind"] in KINDS else 9)
    for i, t in enumerate(shown[:3]):
        y = y0 + 24 * k + i * (tile + 16 * k)
        img.paste(card_input(runs, t, tile), (xs[0], y))
        d.rectangle((xs[0], y, xs[0] + tile - 1, y + tile - 1), outline=GRID, width=k)
        kind = task_data.info(t)["kind"]
        label = rotated_text(KINDS.get(kind, kind), 16 * k, INK)
        img.paste(label, (x0 - 8 * k - label.width, y + (tile - label.height) // 2), label)
        for j, tool in enumerate(tools, 1):
            r = median_run(runs, tool, t)
            im = (Image.open(r["dir"] / "judge" / "reference.png").convert("RGB").resize((tile, tile), Image.LANCZOS)
                  if r and r["delivered"] else placeholder(tile, "not delivered"))
            img.paste(im, (xs[j], y))

    # right: shape score per object
    lx, px0, px1 = 560 * k, 700 * k, 1150 * k
    top, row = 204 * k, 36 * k
    d.text((lx, y0 - 9 * k), "Shape score per object: F-score at 0.25 %", fill=INK, font=font(19 * k))
    d.text((lx, y0 + 16 * k), "Dot: mean of a tool's runs. Line: its lowest to highest run.", fill=INK2, font=font(14 * k))
    y_axis = top + len(tasks) * row - 10 * k
    for t in [0, 0.25, 0.5, 0.75, 1]:
        x = px0 + (px1 - px0) * t
        d.line((x, top - 14 * k, x, y_axis), fill=GRID, width=k)
        d.text((x, y_axis + 6 * k), f"{t:g}", fill=INK2, font=font(15 * k), anchor="mt")
    offs = [(j - (len(tools) - 1) / 2) * 9 * k for j in range(len(tools))]
    for i, t in enumerate(tasks):
        y = top + i * row + 6 * k
        if i and task_data.info(t)["kind"] != task_data.info(tasks[i - 1])["kind"]:
            d.line((lx, y - row / 2, px1, y - row / 2), fill=GRID, width=k)  # between the input kinds
        d.text((lx, y), t.replace("-", " "), fill=INK, font=font(16 * k), anchor="lm")
        for tool, dy in zip(tools, offs):
            vals = per_task(runs, tool, "f025", [t]).get(t)
            if not vals:
                continue
            xm = px0 + (px1 - px0) * mean(vals)
            d.line((px0 + (px1 - px0) * min(vals), y + dy, px0 + (px1 - px0) * max(vals), y + dy), fill=color[tool],
                   width=3 * k)
            d.ellipse((xm - 5 * k, y + dy - 5 * k, xm + 5 * k, y + dy + 5 * k), fill=color[tool], outline="white", width=k)

    # means, which also name the colours
    y = y_axis + 56 * k
    d.text((lx, y - 9 * k), "Mean", fill=INK, font=font(16 * k), anchor="lm")
    x = lx + 52 * k
    for tool in tools:
        s = st[tool]
        d.ellipse((x, y - 15 * k, x + 12 * k, y - 3 * k), fill=color[tool])
        d.text((x + 18 * k, y - 9 * k), f"{tool_name(tools, tool)} {plus_minus(s['f025'])}", fill=INK,
               font=font(16 * k), anchor="lm")
        d.text((x + 18 * k, y + 10 * k), f"judge {plus_minus(s['visual'])}", fill=INK2, font=font(14 * k), anchor="lm")
        x += 190 * k

    lines = ["Judge: two AI judges score how the result looks, 0 to 4. ±: 95 % interval over the runs.",
             agent_line(setting, tasks, runs)]
    for i, line in enumerate(lines):
        d.text((40 * k, H - (58 - 22 * i) * k), line, fill=INK2, font=font(14 * k))
    img.resize((1200, 675), Image.LANCZOS).save(path)


def plus_minus(s):
    """Mean ± half its 95 % interval, or the mean alone."""
    if not s:
        return "-"
    m, lo, hi = s
    return f"{m:.2f}" if lo is None else f"{m:.2f} ± {(hi - lo) / 2:.2f}"


def placeholder(size, text):
    im = Image.new("RGB", (size, size), "#eeeeee")
    ImageDraw.Draw(im).text((size // 2, size // 2), text, fill=INK2, font=font(size // 12), anchor="mm")
    return im


def scan_render(runs, task):
    """The perspective judge view of the ground truth, which for a scan task is the scan the agent gets."""
    return next((p for r in runs if r["task"] == task
                 and (p := r["dir"].parents[2] / "reference" / task / "reference.png").exists()), None)


def input_images(runs, task):
    """What the agent gets, as images: the drawing sheets or photos, or a render of the scan."""
    if task_data.info(task)["kind"] == "scan":
        p = scan_render(runs, task)
        return [Image.open(p).convert("RGB")] if p else []
    folder = task_data.TASKS / task / "input"
    return [Image.open(f).convert("RGB") for f in sorted(folder.rglob("*")) if f.suffix.lower() in (".png", ".jpg", ".jpeg")]


CLOSE_AZIM, CLOSE_ELEV, CLOSE_SHARE = 45, 30, 0.4  # close-ups: view direction, and the share of the object's width shown


def close_basis():
    import math
    import numpy as np
    a, e = math.radians(CLOSE_AZIM), math.radians(CLOSE_ELEV)
    d = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])  # toward the camera
    right = np.cross([0, 1, 0], d)
    right /= np.linalg.norm(right)
    return d, right, np.cross(d, right)


def close_frame(mesh, width):
    """Centre and pixels per metre of the close-ups of an object: a view `width` pixels wide shows CLOSE_SHARE of
    the ground truth's width, at its front-most point moved toward the middle, so an edge and some context show."""
    import numpy as np
    d, right, up = close_basis()
    v = mesh.vertices.view(np.ndarray)
    p = np.stack([v @ right, v @ up, v @ d], 1)
    lo, hi = p[:, :2].min(0), p[:, :2].max(0)
    px = width / ((hi[0] - lo[0]) * CLOSE_SHARE)
    c = p[np.argmax(p[:, 2])].copy()
    to_mid = (lo + hi) / 2 - c[:2]
    c[:2] += to_mid / (np.linalg.norm(to_mid) + 1e-30) * (width / 3 / px)
    return c, px


def closeup(mesh, frame, size, shift=(0, 0, 0), k=3):
    """An orthographic close-up with the triangle edges, flat shaded, front faces drawn far to near.
    Edges fade where the triangles get too small to see apart."""
    import numpy as np
    c, px = frame
    d, right, up = close_basis()
    v = mesh.vertices.view(np.ndarray) + np.asarray(shift)
    f = mesh.faces.view(np.ndarray)
    p = np.stack([v @ right, v @ up, v @ d], 1)
    W, H = size[0] * k, size[1] * k
    tri = np.stack([(p[:, 0] - c[0]) * px * k + W / 2, H / 2 - (p[:, 1] - c[1]) * px * k], 1)[f]
    inside = ((tri[:, :, 0].max(1) > 0) & (tri[:, :, 0].min(1) < W) & (tri[:, :, 1].max(1) > 0)
              & (tri[:, :, 1].min(1) < H))
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-30
    sel = np.nonzero(inside & (n @ d > 0))[0]
    sel = sel[np.argsort(p[f[sel], 2].mean(1))]
    edge = np.median(np.linalg.norm(tri[sel, 0] - tri[sel, 1], axis=1)) / k if len(sel) else 0  # in final pixels
    ink = float(np.clip((edge - 1) / 4, 0.15, 1))
    light = np.array([0.4, 0.8, 0.45]) / np.linalg.norm([0.4, 0.8, 0.45])
    img = Image.new("RGB", (W, H), "#8a929c")
    draw = ImageDraw.Draw(img)
    for i, s in zip(sel, np.clip(n[sel] @ light, 0, 1)):
        g = int(90 + 140 * (0.35 + 0.65 * s))
        e = tuple(round(g + (x - g) * ink) for x in (40, 44, 50))
        draw.polygon([tuple(q) for q in tri[i]], fill=(g, g, g), outline=e)
    return img.resize(size, Image.LANCZOS)


def load_mesh(path):
    import trimesh
    return trimesh.load(path, force="mesh")


def closeups(runs, tools, tasks, folder, size=TURN_SIZE, head=TURN_HEAD):
    """One image per scan object: the median run of each tool, close up at the same spot, with the triangle edges.
    Only scans: there the mesh is what the agent rebuilds."""
    folder.mkdir(parents=True, exist_ok=True)
    for t in tasks:
        if task_data.info(t)["kind"] != "scan":
            continue
        frame = close_frame(load_mesh(task_data.reference(t)), size)
        img = Image.new("RGB", (size * len(tools), size + head), "white")
        d = ImageDraw.Draw(img)
        for j, tool in enumerate(tools):
            d.text((j * size + size // 2, head // 2), tool_name(tools, tool), fill=INK, font=font(18), anchor="mm")
            r = median_run(runs, tool, t)
            im = (closeup(load_mesh(r["dir"] / "result.glb"), frame, (size - 4, size), r["shape"]["translation"])
                  if r and r["delivered"] else placeholder(size - 4, "not delivered"))
            img.paste(im, (j * size + 2, head))
        img.save(folder / f"{t}.jpg", quality=88)


def input_text(task):
    """What the agent gets, in a few words."""
    info, folder = task_data.info(task), task_data.TASKS / task / "input"
    images = [f for f in folder.rglob("*") if f.suffix.lower() in (".png", ".jpg", ".jpeg")]
    if info["kind"] == "scan":
        import trimesh
        n = len(trimesh.load(task_data.scan(task), force="mesh").faces)
        return f"Input: a 3D scan of {n / 1e6:.1f} million triangles"
    if info["kind"] == "drawing":
        text = plural(len(images), "drawing sheet") + (" and notes" if (folder / "notes.txt").exists() else "")
    else:
        text = plural(len(images), "photo") + (" and the overall size" if info.get("input") else "")
    return "Input: " + text


def input_panel(runs, task, path, width, height=TURN_SIZE, head=TURN_HEAD, gap=8):
    """The input with a header line, as wide and high as the object's turntable, so the two line up.
    The sheets or photos fill the panel in one to three rows."""
    ims = input_images(runs, task)
    panel = Image.new("RGB", (width, height + head), "white")
    d = ImageDraw.Draw(panel)
    d.text((width // 2, head // 2), input_text(task), fill=INK, font=font(18), anchor="mm")
    if task_data.info(task)["kind"] == "scan" and ims:
        # three panels: the scan, the close-up of the results' spot and scale with a frame, and that frame
        # zoomed in until the triangles show
        import numpy as np
        scan, cell = load_mesh(task_data.scan(task)), width // 3
        c, px = close_frame(scan, cell)
        v, f = scan.vertices.view(np.ndarray), scan.faces.view(np.ndarray)
        zoom = 8 / np.median(np.linalg.norm(v[f[:, 0]] - v[f[:, 1]], axis=1))  # triangles about 8 pixels wide
        mid = closeup(scan, (c, px), (cell - 4, height))
        box = (cell - 4) * px / zoom / 2
        ImageDraw.Draw(mid).rectangle(((cell - 4) / 2 - box, height / 2 - box, (cell - 4) / 2 + box, height / 2 + box),
                                      outline=COLORS[1], width=2)
        pics = [ims[0].resize((cell - 4, height), Image.LANCZOS), mid, closeup(scan, (c, zoom), (cell - 4, height))]
        labels = [input_text(task).removeprefix("Input: "), "Close-up, at the spot of the results", "Its triangles, inside the frame"]
        panel = Image.new("RGB", (width, height + head), "white")
        d = ImageDraw.Draw(panel)
        for j, (pic, label) in enumerate(zip(pics, labels)):
            d.text((j * cell + cell // 2, head // 2), label, fill=INK, font=font(15), anchor="mm")
            panel.paste(pic, (j * cell + 2, head))
        panel.save(path, quality=88)
        return
    best = None
    for rows in range(1, min(3, len(ims)) + 1):
        per = -(-len(ims) // rows)
        groups = [ims[i:i + per] for i in range(0, len(ims), per)]
        h = (height - gap * (rows - 1)) / rows
        # each row at height h, scaled down to fit the width
        scales = [min(1.0, (width - gap * (len(g) - 1)) / sum(im.width * h / im.height for im in g)) for g in groups]
        area = sum(sum(im.width * h / im.height for im in g) * h * k * k for g, k in zip(groups, scales))
        if best is None or area > best[0]:
            best = (area, groups, h, scales)
    if best:
        _, groups, h, scales = best
        y = head + (height - sum(h * k for k in scales) - gap * (len(groups) - 1)) / 2
        for g, k in zip(groups, scales):
            rh = max(1, round(h * k))
            thumbs = [im.resize((max(1, round(im.width * rh / im.height)), rh), Image.LANCZOS) for im in g]
            x = (width - sum(t.width for t in thumbs) - gap * (len(thumbs) - 1)) / 2
            for t in thumbs:
                panel.paste(t, (round(x), round(y)))
                d.rectangle((round(x), round(y), round(x) + t.width - 1, round(y) + rh - 1), outline=GRID)
                x += t.width + gap
            y += rh + gap
    panel.save(path, quality=88)


def input_tile(runs, task, size):
    """The input in one square: a scan's render, or up to four sheets or photos in a grid."""
    ims = input_images(runs, task)
    tile = Image.new("RGB", (size, size), "white")
    if not ims:
        return placeholder(size, "no input")
    if len(ims) == 1:
        im = ims[0].copy()
        im.thumbnail((size, size), Image.LANCZOS)
        tile.paste(im, ((size - im.width) // 2, (size - im.height) // 2))
        return tile
    half = size // 2
    for k, im in enumerate(ims[:4]):
        im = im.copy()
        im.thumbnail((half - 6, half - 6), Image.LANCZOS)
        x, y = (k % 2) * half, (k // 2) * half
        tile.paste(im, (x + (half - im.width) // 2, y + (half - im.height) // 2))
    return tile


def overview(runs, tools, tasks, path, cell=320):
    """The input and the median run of each tool per object, from the perspective judge view."""
    label_w, head, cap = 170, 50, 40
    cols = ["Input"] + [tool_name(tools, t) for t in tools]
    img = Image.new("RGB", (label_w + len(cols) * cell, head + len(tasks) * (cell + cap)), "white")
    d = ImageDraw.Draw(img)
    for j, c in enumerate(cols):
        d.text((label_w + j * cell + cell // 2, head // 2), c, fill=INK, font=font(26), anchor="mm")
    for i, t in enumerate(tasks):
        y = head + i * (cell + cap)
        label, size = t, 26
        if d.textlength(label, font=font(size)) > label_w - 12:
            label = label.replace("-", "-\n", 1)  # a long name goes on two lines
        while size > 12 and max(d.textlength(x, font=font(size)) for x in label.split("\n")) > label_w - 12:
            size -= 1
        d.multiline_text((label_w // 2, y + cell // 2), label, fill=INK, font=font(size), anchor="mm", align="center")
        img.paste(input_tile(runs, t, cell - 4), (label_w, y))
        kind = task_data.info(t)["kind"]
        d.text((label_w + cell // 2, y + cell + 4), KINDS.get(kind, kind), fill=INK2, font=font(20), anchor="mt")
        for j, tool in enumerate(tools, 1):
            r = median_run(runs, tool, t)
            if r and r["delivered"]:
                im = Image.open(r["dir"] / "judge" / "reference.png").convert("RGB").resize((cell - 4, cell - 4), Image.LANCZOS)
                vis = "-" if r["visual"] is None else f"{r['visual']:.1f}"
                text = f"F 0.25 %: {r['f025']:.2f}   judge {vis}"
            else:
                im, text = placeholder(cell - 4, "not delivered"), "F 0   judge 0"
            img.paste(im, (label_w + j * cell, y))
            d.text((label_w + j * cell + cell // 2, y + cell + 4), text, fill=INK2, font=font(20), anchor="mt")
    img.save(path)


def turntables(runs, tools, tasks, folder, frames=36, size=TURN_SIZE):
    """One GIF per object: the median run of each tool, turning in sync. The ground truth is left out,
    so it is not taken for the input."""
    folder.mkdir(parents=True, exist_ok=True)
    head = TURN_HEAD
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        jobs, panels = [], {}
        for t in tasks:
            ref = task_data.reference(t)
            cams = render.turntable(ref, frames)
            panels[t] = []
            for tool in tools:
                r = median_run(runs, tool, t)
                if r and r["delivered"]:
                    out = tmp / t / tool
                    fit = (1, r["shape"]["translation"])
                    jobs.append((r["dir"] / "result.glb", cams, [(c, size, out / f"{c}.png") for c in cams], fit))
                    panels[t].append((tool_name(tools, tool), out))
                else:
                    panels[t].append((tool_name(tools, tool), None))
        render.render(jobs)
        for t in tasks:
            gif = []
            for i in range(frames):
                im = Image.new("RGB", (size * len(panels[t]), size + head), "white")
                d = ImageDraw.Draw(im)
                for j, (name, out) in enumerate(panels[t]):
                    d.text((j * size + size // 2, head // 2), name, fill=INK, font=font(18), anchor="mm")
                    im.paste(Image.open(out / f"t{i:02d}.png").convert("RGB") if out else placeholder(size, "not delivered"),
                             (j * size, head))
                gif.append(im)
            palette = gif[0].quantize(colors=64, method=Image.Quantize.MEDIANCUT)
            gif = [g.quantize(palette=palette, dither=Image.Dither.NONE) for g in gif]
            gif[0].save(folder / f"{t}.gif", save_all=True, append_images=gif[1:], duration=90, loop=0, optimize=True)


def report(stamps, out, tools, readme=None):
    runs, setting = load(stamps, tools)
    order = list(KINDS)
    tasks = sorted({r["task"] for r in runs}, key=lambda t: (order.index(k) if (k := task_data.info(t)["kind"]) in order
                                                             else len(order), t))
    st = stats(runs, tools, tasks)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.md").write_text(results_md(runs, st, tools, tasks, setting, stamps), encoding="utf-8")
    card(st, tools, setting, tasks, runs, out / "card.png")
    overview(runs, tools, tasks, out / "overview.png")
    turntables(runs, tools, tasks, out / "turntables")
    closeups(runs, tools, tasks, out / "closeups")
    (out / "inputs").mkdir(exist_ok=True)
    for t in tasks:
        input_panel(runs, t, out / "inputs" / f"{t}.jpg", TURN_SIZE * len(tools))
    if readme and out == ROOT / "results":
        fill_readme(readme, st, tools, tasks, setting, runs)
    print(summary_table(st, tools, tasks))
    print("report in", out)
