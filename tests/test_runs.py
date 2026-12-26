"""Discarded runs: kept aside, never counted, and run again fresh."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bench  # noqa: E402
from scoring import judge  # noqa: E402


def make(d, **record):
    d.mkdir(parents=True)
    if record:
        (d / "run.json").write_text(json.dumps(record))


def test_discard_keeps_every_attempt(tmp_path):
    for _ in range(3):
        make(tmp_path / "stool" / "moon" / "1")
        bench.discard(tmp_path / "stool" / "moon" / "1")
    names = sorted(p.name for p in (tmp_path / "stool" / "moon").iterdir())
    assert names == ["1.discarded", "1.discarded-2", "1.discarded-3"]


def test_discarded_runs_are_not_counted(tmp_path):
    make(tmp_path / "stool" / "moon" / "1", outcome="finished")
    make(tmp_path / "stool" / "moon" / "2.discarded", outcome="usage-limit")
    assert list(judge.sets(tmp_path, ["moon"])) == [("stool", 1)]


def test_redo_runs_missing_and_cut_off_runs_fresh(tmp_path):
    runs = ["stool/moon/1", "stool/moon/2", "bookcase/moon/1", "bookcase/moon/2"]
    (tmp_path / "plan.json").write_text(json.dumps({"model": "m", "effort": "high", "minutes": 30, "runs": runs}))
    make(tmp_path / "stool" / "moon" / "1", outcome="finished")
    make(tmp_path / "stool" / "moon" / "2.discarded", outcome="usage-limit")
    make(tmp_path / "bookcase" / "moon" / "1")  # cut off by a reboot: no run.json
    plan, jobs = bench.redo_jobs(tmp_path)
    assert plan["minutes"] == 30
    assert [j.relative_to(tmp_path).as_posix() for j in jobs] == runs[1:]
    assert not (tmp_path / "bookcase" / "moon" / "1").exists()
    assert (tmp_path / "bookcase" / "moon" / "1.discarded").is_dir()
