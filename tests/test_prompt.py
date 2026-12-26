"""The README shows the prompt that runs use."""
import re
from pathlib import Path

from scoring import tasks

ROOT = Path(__file__).resolve().parent.parent


def test_readme_shows_the_prompt():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    shown = re.search(r"### Prompt\n\n.*?```text\n(.*?)```", readme, re.S).group(1)
    assert shown.strip() == (ROOT / "prompts" / "build.md").read_text(encoding="utf-8").strip()


def test_every_task_fills_the_prompt():
    assert tasks.folders()
    for folder in tasks.folders():
        text = tasks.prompt(folder.name, "Blender")
        assert "{" not in text and "  " not in text and "\n\n\n" not in text, text
