"""Agentic 3D Modeling Bench. python bench.py setup | run | score | judge | report | score-pair"""
import argparse
import hashlib
import json
import lzma
import os
import re
import shutil
import subprocess
import tarfile
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from scoring import delivery, render, tasks

ROOT = Path(__file__).resolve().parent
ASSETS = {
    "neutral.hdr": ("https://media.githubusercontent.com/media/KhronosGroup/glTF-Sample-Environments/"
                    "4fc29557763275b8519b42920f85ad0ca1822f22/neutral.hdr",
                    "7d9f7cbea5017aa0bd20aaaa3aafcb906b33f376ff4aab31774ae7f90b17a622"),
    "lut_sheen_E.png": ("https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Renderer/"
                        "4a0d967f1057d5eb8024b5f272363ee7522efc16/assets/images/lut_sheen_E.png",
                        "4750d5900c74dce10850824dbddfd1e58d1f6b17bdba2ee2e3d8ac7706c8efdc"),
}
JUDGE_SIZE = 1024

IMAGES = ["base", "blender", "moon", "threejs", "proxy"]
TOOLS = {"blender": "Blender", "moon": "the moon CLI", "threejs": "three.js"}
RUNS = ROOT / "runs"
# Run containers sit on an internal network. The proxy is their only way out.
NET, EGRESS, PROXY = "a3d-internal", "a3d-egress", "a3d-proxy"
PROXY_URL = f"http://{PROXY}:3128"
TOKEN_FILE = Path.home() / ".agentic-3d-modeling-bench" / "token"
# Shortly before the time limit, a hook adds this note after the agent's next tool call, once.
WARN_MINUTES = 3
WARNING = ("About %s left. Wrap up: finish the current step and make sure result.glb "
           "is written from your final design.")
CODE = {".py", ".moon", ".js", ".mjs", ".cjs", ".ts"}
USAGE_LIMIT = re.compile(r"usage limit|hit your limit|limit reached|limit will reset", re.I)
SHELL_KINDS = [("blender", r"(^|[\s;&|(])blender\s"), ("moon", r"(^|[\s;&|(])moon\s"),
               ("node", r"(^|[\s;&|(])(node|npm|npx)\s"), ("python", r"(^|[\s;&|(])python3?\s"),
               ("files", r"^\s*(ls|cat|head|tail|mkdir|cp|mv|rm|find)\b")]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fetch(url, path, digest):
    """Download url to path unless it is there, and check its hash."""
    if not path.exists():
        print("fetching", url)
        part = path.with_suffix(path.suffix + ".part")
        req = urllib.request.Request(url, headers={"User-Agent": "agentic-3d-modeling-bench"})
        with urllib.request.urlopen(req) as r, open(part, "wb") as f:
            shutil.copyfileobj(r, f)
        part.replace(path)
    if sha256(path) != digest:
        raise SystemExit(f"{path}: hash does not match {digest}")


def same_numbers(a, b, tol=1e-9):
    """Equal, with numbers within tol."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same_numbers(a[k], b[k], tol) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same_numbers(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= tol
    return a == b


def build_images():
    for name in IMAGES:
        subprocess.run(["docker", "build", "-t", f"agentic3d-{name}", str(ROOT / "docker" / name)], check=True)


def setup(args):
    if not args.no_images:
        build_images()
    if not (ROOT / "node_modules").exists():
        if not shutil.which("npm"):
            raise SystemExit("npm is missing: install Node.js 22")
        subprocess.run([shutil.which("npm"), "ci"], cwd=ROOT, check=True)
    (ROOT / "assets").mkdir(exist_ok=True)
    for name, (url, digest) in ASSETS.items():
        fetch(url, ROOT / "assets" / name, digest)

    found = tasks.folders(args.task)
    for t in found:
        for packed in t.rglob("*.xz"):  # large files are packed in the repository
            if not packed.with_suffix("").exists():
                packed.with_suffix("").write_bytes(lzma.decompress(packed.read_bytes()))
        for f in (tasks.reference(t.name), t / "CREDITS"):
            if not f.exists():
                raise SystemExit(f"{t.name}: {f.name} is missing")
        cams, path = render.cameras(tasks.reference(t.name)), t / "cameras.json"
        if not (path.exists() and same_numbers(json.loads(path.read_text()), cams)):  # last-digit noise across machines
            path.write_text(json.dumps(cams, indent=1))
    print(f"{len(found)} tasks ready")


def docker(*args, **kw):
    return subprocess.run(["docker", *args], **kw)


def start_proxy():
    """Create the networks and start the proxy afresh, so it has the current allowlist."""
    for net, flags in ((NET, ["--internal"]), (EGRESS, [])):
        if docker("network", "inspect", net, capture_output=True).returncode:
            docker("network", "create", *flags, net, check=True, capture_output=True)
    docker("rm", "-f", PROXY, capture_output=True)
    docker("run", "-d", "--name", PROXY, "--network", EGRESS, "agentic3d-proxy", check=True, capture_output=True)
    docker("network", "connect", NET, PROXY, check=True)


def login_token():
    """The long-lived subscription token from claude setup-token, never stored in the repository."""
    token = os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") or (TOKEN_FILE.read_text().strip() if TOKEN_FILE.exists() else "")
    if not token:
        raise SystemExit(f"No login for the run containers. Run claude setup-token and put the token in {TOKEN_FILE} "
                         "or in the environment variable CLAUDE_CODE_OAUTH_TOKEN.")
    return token


def image_versions(tool):
    image = f"agentic3d-{tool}"
    lines = docker("run", "--rm", image, "cat", "/etc/bench/versions", capture_output=True, text=True, check=True).stdout
    image_id = docker("image", "inspect", "-f", "{{.Id}}", image, capture_output=True, text=True, check=True).stdout
    return {"image": image_id.strip(), **dict(line.split(" ", 1) for line in lines.splitlines() if line)}


def log_stats(evs):
    """Model, turns, cost and tool calls from a stream-json log."""
    init = next((e for e in evs if e.get("subtype") == "init"), {})
    result = next((e for e in reversed(evs) if e.get("type") == "result"), {})
    models, calls = set(), {}
    for ev in evs:
        if ev.get("type") != "assistant":
            continue
        models.add((ev.get("message") or {}).get("model"))
        for block in (ev.get("message") or {}).get("content") or []:
            if block.get("type") != "tool_use":
                continue
            name = block.get("name", "?")
            if name == "Bash":
                command = str((block.get("input") or {}).get("command", ""))
                name += ":" + next((k for k, pat in SHELL_KINDS if re.search(pat, command)), "other")
            calls[name] = calls.get(name, 0) + 1
    return {
        "model": init.get("model"),
        "models": sorted(m for m in models if m and m != "<synthetic>"),
        "claude_code": init.get("claude_code_version"),
        "tools_offered": init.get("tools", []),
        "turns": result.get("num_turns", 0),
        "cost_usd": result.get("total_cost_usd"),
        "tool_calls": dict(sorted(calls.items())),
    }


def outcome_of(evs, timed_out):
    if timed_out:
        return "time"
    result = next((e for e in reversed(evs) if e.get("type") == "result"), None)
    errors = [str(result.get("result", ""))] if result and result.get("is_error") else []
    errors += [str(e.get("error")) for e in evs if e.get("type") == "assistant" and e.get("error")]
    if any(e == "rate_limit" or USAGE_LIMIT.search(e) for e in errors):
        return "usage-limit"
    return "error" if errors or not result else "finished"


def warning_settings():
    """Claude Code settings with a PostToolUse hook that adds WARNING once, from BENCH_WARN_AT on."""
    note = json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": WARNING}})
    script = ('now=$(date +%s); [ "$now" -ge "$BENCH_WARN_AT" ] || exit 0; '
              '[ -e /tmp/bench-warned ] && exit 0; : > /tmp/bench-warned; '
              'left=$(( (BENCH_END_AT - now + 59) / 60 )); '
              '[ "$left" -gt 1 ] && left="$left minutes" || left="1 minute"; '
              f"printf '{note.replace('%', '%%').replace('%%s', '%s')}' \"$left\"")
    return json.dumps({"hooks": {"PostToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": script}]}]}})


def stale_sources(files):
    """Code files the agent changed after it last wrote result.glb."""
    result = files / "result.glb"
    if not result.exists():
        return []
    t = result.stat().st_mtime
    return sorted(str(p.relative_to(files)) for p in files.rglob("*") if p.suffix in CODE and p.stat().st_mtime > t + 1
                  and not {"node_modules", "input", "tmp", "temp"} & set(p.parts))


def rerun_moon(name, image, evs, run_dir):
    """Run the .moon file of the agent's last moon run that wrote result.glb again, in its final state and
    with the same flags, and compare the output with result.glb."""
    last = None
    for text in delivery.bash_commands(evs):
        heredoc = r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n.*?\n\1(?:\n|$)"
        bodies = [h.span() for h in re.finditer(heredoc, text, flags=re.S)]
        for m in re.finditer(r"moon run\s+(\S+\.moon)([^;&|\n>]*)", text):
            if not re.search(r"(?:-o|--output)\s+\S*result\.glb\b", m.group(2)):
                continue
            # a cd counts only in the same script: the heredoc holding the run, or the command outside heredocs
            inside = next((s for s, e in bodies if s <= m.start() < e), None)
            before = text[inside:m.start()] if inside is not None else re.sub(heredoc, "\n", text[:m.start()], flags=re.S)
            while (shorter := re.sub(r"\([^()]*\)", "", before)) != before:  # a cd in a closed ( ... ) subshell stays there
                before = shorter
            cd = re.findall(r"\bcd\s+([^\s;&|)]+)", before)
            flags = re.sub(r"(?:-o|--output)\s+\S+", "", m.group(2)).split()
            last = (cd[-1] if cd else "/work", m.group(1), flags)
    if not last:
        return {"done": False, "reason": "no moon run that wrote result.glb"}
    folder, design, flags = last
    p = docker("run", "--rm", "--network", "none", "-v", f"{name}:/work", "-w", folder.strip("'\""), image, "sh", "-c",
               'moon run "$@" -o /tmp/rerun.glb >/tmp/rerun.log 2>&1 && cat /tmp/rerun.glb || { tail -c 1500 /tmp/rerun.log >&2; exit 1; }',
               "sh", design.strip("'\""), *flags, capture_output=True, timeout=600)
    info = {"design": design, "flags": flags}
    if p.returncode:
        return {"done": False, **info, "reason": p.stderr.decode("utf-8", "replace")[-1500:]}
    out = run_dir / "rerun.glb"
    out.write_bytes(p.stdout)
    result = run_dir / "result.glb"
    same = result.exists() and delivery.same_glb(result.read_bytes(), p.stdout)
    return {"done": True, **info, "same": same, **({} if same else delivery.compare_geometry(result, out))}


def discard(run_dir):
    """Move a run that cannot count aside, as <n>.discarded, so its slot can be run again fresh."""
    target = run_dir.with_name(run_dir.name + ".discarded")
    k = 1
    while target.exists():
        k += 1
        target = run_dir.with_name(f"{run_dir.name}.discarded-{k}")
    run_dir.rename(target)
    return target


def run_one(run_dir, tool, args, versions, token):
    """One run in a fresh container and session. A run stopped by the usage limit is discarded."""
    name = "a3d-" + "-".join(run_dir.relative_to(RUNS).parts)
    image = f"agentic3d-{tool}"
    record_file = run_dir / "run.json"
    task = run_dir.parent.parent.name
    prompt = tasks.prompt(task, TOOLS[tool])
    run_dir.mkdir(parents=True)
    (run_dir / "prompt.md").write_text(prompt + "\n", encoding="utf-8")
    docker("volume", "rm", name, capture_output=True)
    docker("volume", "create", name, check=True, capture_output=True)
    seed = subprocess.Popen(["docker", "run", "--rm", "-i", "--network", "none", "-v", f"{name}:/work", image,
                             "tar", "-x", "-C", "/work"], stdin=subprocess.PIPE)
    with tarfile.open(fileobj=seed.stdin, mode="w|") as tar:
        tar.add(tasks.TASKS / task / "input", "input",
                filter=lambda m: None if m.name.endswith(".xz") else m)  # the packed scan, unpacked beside it
    seed.stdin.close()
    if seed.wait():
        raise SystemExit(f"{name}: could not copy the input")
    minutes = args.minutes
    now = int(time.time())
    cmd = ["run", "--rm", "-i", "--init", "--name", name, "--network", NET, "--shm-size", "2g",
           "--security-opt", f"seccomp={ROOT / 'docker' / 'seccomp.json'}", "-v", f"{name}:/work",
           "-e", "CLAUDE_CODE_OAUTH_TOKEN", "-e", f"HTTPS_PROXY={PROXY_URL}", "-e", f"HTTP_PROXY={PROXY_URL}",
           "-e", "NO_PROXY=localhost,127.0.0.1",
           "-e", f"BENCH_WARN_AT={now + int(max(minutes - WARN_MINUTES, 0) * 60)}",
           "-e", f"BENCH_END_AT={now + int(max(minutes, 0) * 60)}", image,
           "claude", "-p", "--model", args.model, "--effort", args.effort, "--output-format", "stream-json", "--verbose",
           "--permission-mode", "bypassPermissions", "--disallowedTools", "WebSearch,WebFetch",
           "--strict-mcp-config", "--disable-slash-commands", "--settings", warning_settings(),
           "--include-hook-events"]
    started = datetime.now(timezone.utc)
    timed_out = False
    with open(run_dir / "log.jsonl", "w", encoding="utf-8") as out, open(run_dir / "stderr.txt", "a") as err:
        proc = subprocess.Popen(["docker", *cmd], stdin=subprocess.PIPE, stdout=out, stderr=err, text=True,
                                encoding="utf-8", env=dict(os.environ, CLAUDE_CODE_OAUTH_TOKEN=token))
        proc.stdin.write(prompt)
        proc.stdin.close()
        try:
            proc.wait(timeout=max(minutes, 0) * 60)
        except subprocess.TimeoutExpired:
            timed_out = True
            # SIGINT lets Claude Code write its result, with the cost
            docker("kill", "--signal", "INT", name, capture_output=True)
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                pass
            while proc.poll() is None:  # the container may not be up yet
                docker("kill", name, capture_output=True)
                time.sleep(1)
    ended = datetime.now(timezone.utc)

    # The workspace without node_modules, and the result
    files = run_dir / "files"
    shutil.rmtree(files, ignore_errors=True)
    dump = subprocess.Popen(["docker", "run", "--rm", "--network", "none", "-v", f"{name}:/work", image,
                             "tar", "-c", "-C", "/work", "--exclude=node_modules", "."], stdout=subprocess.PIPE)
    with tarfile.open(fileobj=dump.stdout, mode="r|") as tar:
        tar.extractall(files, filter="data")
    dump.wait()
    result = run_dir / "result.glb"
    result.unlink(missing_ok=True)
    if (files / "result.glb").exists():
        shutil.copyfile(files / "result.glb", result)

    evs = delivery.events(run_dir / "log.jsonl")
    record = {"task": task, "tool": tool, "n": int(run_dir.name),
              "model_requested": args.model, "effort": args.effort, "minutes": args.minutes,
              **log_stats(evs), "versions": versions,
              "started": started.isoformat(timespec="seconds"),
              "ended": ended.isoformat(timespec="seconds"),
              "seconds": round((ended - started).total_seconds()),
              "outcome": outcome_of(evs, timed_out)}
    record["web_calls"] = sum(v for k, v in record["tool_calls"].items() if k.startswith("Web"))
    if tool == "moon":
        record["moon_downloads"] = sum(len(re.findall(r"moon: (updating|downloading)", t))
                                       for t in delivery.tool_outputs(evs))
    record["delivery"] = delivery.check(result, tool, evs)
    record["warned"] = any(e.get("type") != "assistant" and WARNING.split("%s")[1][:30] in json.dumps(e) for e in evs)
    record["stale_sources"] = stale_sources(files)
    if tool == "moon" and record["delivery"]["delivered"] and record["outcome"] != "usage-limit":
        record["rerun"] = rerun_moon(name, image, evs, run_dir)
    record_file.write_text(json.dumps(record, indent=1), encoding="utf-8")
    docker("volume", "rm", name, capture_output=True)
    if record["outcome"] == "usage-limit":
        record["discarded"] = str(discard(run_dir))
    return record


def redo_jobs(stamp_dir):
    """The plan of a runs folder and its runs without a record. A folder of a run cut off without a record,
    such as by a reboot, is discarded first."""
    plan_file = stamp_dir / "plan.json"
    if not plan_file.exists():
        raise SystemExit(f"{stamp_dir}: no plan.json")
    plan = json.loads(plan_file.read_text())
    jobs = [stamp_dir / p for p in plan["runs"] if not (stamp_dir / p / "run.json").exists()]
    for d in jobs:
        if d.exists():
            print("discarded", discard(d).relative_to(stamp_dir), flush=True)
    return plan, jobs


def run(args):
    token = login_token()
    start_proxy()
    if args.redo:
        stamp_dir = Path(args.redo).resolve()
        plan, jobs = redo_jobs(stamp_dir)
        args = argparse.Namespace(**{**vars(args), **{k: plan[k] for k in ("model", "effort", "minutes")}})
        # one batch per task and repeat, as in the first call
        keys = list(dict.fromkeys((d.parent.parent.name, d.name) for d in jobs))
        batches = [[d for d in jobs if (d.parent.parent.name, d.name) == k] for k in keys]
    else:
        stamp_dir = RUNS / datetime.now().strftime("%Y%m%d-%H%M%S")
        tools = args.tool or list(TOOLS)
        batches = [[stamp_dir / t.name / tool / str(n) for tool in tools]
                   for n in range(1, args.repeat + 1) for t in tasks.folders(args.task)]
        stamp_dir.mkdir(parents=True)
        (stamp_dir / "plan.json").write_text(json.dumps(
            {"model": args.model, "effort": args.effort, "minutes": args.minutes,
             "runs": [d.relative_to(stamp_dir).as_posix() for b in batches for d in b]}, indent=1), encoding="utf-8")
    versions = {tool: image_versions(tool) for tool in {d.parent.name for b in batches for d in b}}
    limited = threading.Event()

    def one(run_dir):
        if limited.is_set():
            return
        label = "/".join(run_dir.relative_to(stamp_dir).parts)
        print("start", label, flush=True)
        r = run_one(run_dir, run_dir.parent.name, args, versions[run_dir.parent.name], token)
        if r["outcome"] == "usage-limit":
            limited.set()
            print(f"end {label}: usage limit, discarded", flush=True)
            return
        d = r["delivery"]
        print(f"end {label}: {r['outcome']}, {r['seconds'] / 60:.0f} min, {r['turns']} turns, "
              + ("delivered" if d["delivered"] else f"not delivered ({d['reason']})"), flush=True)

    try:
        for batch in batches:
            if limited.is_set():
                break
            with ThreadPoolExecutor(max(1, args.parallel)) as pool:
                list(pool.map(one, batch))
    finally:
        log = docker("exec", PROXY, "cat", "/var/log/squid/access.log", capture_output=True, text=True).stdout
        stamp_dir.mkdir(parents=True, exist_ok=True)
        with open(stamp_dir / "proxy.log", "a", encoding="utf-8") as f:
            f.write(log)
    if limited.is_set():
        print(f"The usage limit stopped this call. Once it has reset, run the rest fresh: python bench.py run --redo {stamp_dir}")
    print("runs in", stamp_dir)


def score_pair(args):
    """Shape score of one result against one reference, as JSON."""
    from scoring import fscore
    out = fscore.score_files(args.reference, args.result, samples=args.samples, seed=args.seed,
                             variants=args.variants)
    print(json.dumps(out, indent=1))


def runs_dirs(given):
    """The runs folders given, or all of runs/."""
    dirs = [Path(d).resolve() for d in given] if given else sorted(p for p in RUNS.iterdir() if p.is_dir())
    if not dirs:
        raise SystemExit("no runs folders")
    return dirs


def score(args):
    """Delivery check, shape score and judge renders of every run (score.json, judge/), and of the reference (<runs>/reference/<task>/)."""
    from scoring import fscore
    jobs = []
    for stamp in runs_dirs(args.runs):
        # The reference is rendered again here, by the same renderer as the results
        records = [r for r in sorted(stamp.glob("*/*/*/run.json")) if r.parent.name.isdigit()]
        for task in sorted({r.parent.parent.parent.name for r in records}):
            ref = stamp / "reference" / task
            if args.force or not all((ref / f"{v}.png").exists() for v in render.JUDGE_VIEWS):
                cams = json.loads((tasks.TASKS / task / "cameras.json").read_text())
                jobs.append((tasks.reference(task), cams, [(v, JUDGE_SIZE, ref / f"{v}.png") for v in render.JUDGE_VIEWS]))
        for record in records:
            run_dir = record.parent
            if (run_dir / "score.json").exists() and not args.force:
                continue
            task, tool = run_dir.parent.parent.name, run_dir.parent.name
            print("scoring", run_dir.relative_to(stamp.parent), flush=True)
            result = run_dir / "result.glb"
            out = {"delivery": delivery.check(result, tool), "shape": None}
            if out["delivery"]["delivered"] and tasks.scan(task):
                out["delivery"].update(delivery.check_copy(result, tasks.scan(task)))
            if out["delivery"]["delivered"]:
                out["shape"] = fscore.score_files(tasks.reference(task), result, seed=args.seed)
                cams = json.loads((tasks.TASKS / task / "cameras.json").read_text())
                views = [(v, JUDGE_SIZE, run_dir / "judge" / f"{v}.png") for v in render.JUDGE_VIEWS]
                jobs.append((result, cams, views, (1, out["shape"]["translation"])))
                print("  F", ", ".join(f"{k}: {v}" for k, v in out["shape"]["f"].items()), flush=True)
            else:
                print("  not delivered:", out["delivery"]["reason"], flush=True)
            (run_dir / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    if jobs:
        render.render(jobs)


def judge(args):
    from scoring import judge as j
    j.judge_all(runs_dirs(args.runs), TOOLS, parallel=args.parallel, judges=args.judges)


def report(args):
    from scoring import report as r
    r.report(runs_dirs(args.runs), Path(args.out).resolve(), TOOLS, readme=ROOT / "README.md")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("setup", help="build the container images, check the tasks, write the cameras")
    s.add_argument("--task", nargs="*", help="only these tasks")
    s.add_argument("--no-images", action="store_true", help="do not build the container images")
    s.set_defaults(func=setup)
    s = sub.add_parser("run", help="agent runs in containers, in batches of one run per tool")
    s.add_argument("--task", nargs="*", help="only these tasks")
    s.add_argument("--tool", nargs="*", choices=list(TOOLS), help="only these tools")
    s.add_argument("--repeat", type=int, default=1, help="runs per task and tool")
    s.add_argument("--parallel", type=int, default=1, help="runs of a batch at once")
    s.add_argument("--model", default="claude-opus-5-6", help="Claude Code model, such as opus or claude-opus-5-5")
    s.add_argument("--effort", default="high", help="Claude Code effort: low, medium, high, xhigh or max")
    s.add_argument("--minutes", type=float, default=30, help="time limit per run")
    s.add_argument("--redo", metavar="RUNS_DIR", help="run the discarded and not started runs of a runs folder again, fresh, with its settings")
    s.set_defaults(func=run)
    s = sub.add_parser("score-pair", help="shape score of one result against one reference, as JSON")
    s.add_argument("reference", help="reference glb")
    s.add_argument("result", help="result glb")
    s.add_argument("--samples", type=int, default=1_500_000, help="surface samples per model")
    s.add_argument("--seed", type=int, default=0, help="seed for the samples and the fit")
    s.add_argument("--variants", action="store_true", help="also raw, aligned and visible, for diagnostics")
    s.set_defaults(func=score_pair)
    s = sub.add_parser("score", help="delivery check, shape score and judge renders of every run")
    s.add_argument("runs", nargs="*", help="runs folders, by default all of runs/")
    s.add_argument("--force", action="store_true", help="score again runs that have a score")
    s.add_argument("--seed", type=int, default=0, help="seed for the samples and the fit")
    s.set_defaults(func=score)
    s = sub.add_parser("judge", help="judge scores of every set: run n of each tool for one task")
    s.add_argument("runs", nargs="*", help="runs folders, by default all of runs/")
    s.add_argument("--judges", nargs="*", default=["astra", "fable"], help="only these judges")
    s.add_argument("--parallel", type=int, default=2, help="judge calls at once")
    s.set_defaults(func=judge)
    s = sub.add_parser("report", help="results/results.md, the README table, the card, overview and turntables")
    s.add_argument("runs", nargs="*", help="runs folders of one model and effort, by default all of runs/")
    s.add_argument("--out", default=str(ROOT / "results"), help="output folder. The README is filled only for results/")
    s.set_defaults(func=report)
    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
