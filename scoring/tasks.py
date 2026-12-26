"""The tasks: a folder with task.json, CREDITS, input/ and the reference model."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks"
PROMPT = ROOT / "prompts" / "build.md"
INPUTS = ROOT / "prompts" / "inputs.json"


def folders(only=None):
    found = sorted(p.parent for p in TASKS.glob("*/task.json"))
    unknown = set(only or []) - {p.name for p in found}
    if unknown:
        raise SystemExit(f"no such task: {', '.join(sorted(unknown))}")
    return [p for p in found if not only or p.name in only]


def info(name):
    return json.loads((TASKS / name / "task.json").read_text(encoding="utf-8"))


def reference(name):
    return TASKS / name / info(name)["reference"]


def scan(name):
    """The scan the agent gets, or None."""
    return TASKS / name / "input" / "scan.glb" if info(name)["kind"] == "scan" else None


def prompt(name, tool):
    """The shared text, with the text of the input kind and the task's own size and front."""
    task = info(name)
    text = PROMPT.read_text(encoding="utf-8").strip().replace("{tool}", tool)
    kind = json.loads(INPUTS.read_text(encoding="utf-8"))[task["kind"]]
    for key in ("input", "look", "pose"):
        text = text.replace("{" + key + "}", " ".join(filter(None, [kind.get(key), task.get(key)])))
    return text.replace("\n\n\n\n", "\n\n")  # a kind without a text for a paragraph
