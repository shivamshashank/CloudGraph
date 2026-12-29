"""Tests for the result page, which grows with the study."""

import importlib.util
import json
import sys
from pathlib import Path

from app.research import scoring

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
_spec = importlib.util.spec_from_file_location(
    "write_result", SCRIPTS / "write_result.py"
)
writer = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(writer)


def _page(size, stand_in=False):
    """Raw is always right. Hybrid is right in every second incident."""
    names = [f"orca-{n}" for n in range(size)]
    score = {"none": 0, "raw": 1, "search": 0, "single": 0}
    runs = [
        {
            "incident": name,
            "condition": method,
            "system": "ts" if n % 3 else "hs",
            "scores": dict.fromkeys(scoring.MEASURES, score.get(method, n % 2)),
            "first_is_right": True,
            "claims": [],
            "cost": 0.01,
            "tokens": 1,
            "calls": 1,
        }
        for n, name in enumerate(names)
        for method in writer.METHODS
    ]
    rule = dict.fromkeys(names, {"most worsened service": 0.5})
    summary = {"total_cost": 1.0, "failed_attempts": 0, "runs_missing": 0}
    summary |= scoring.summarise(runs, rule)
    settings = {"incidents": names, "stand_in": stand_in, "model": "m"}
    rows = [{**run, "right_service": run["scores"]["right_service"]} for run in runs]
    return writer.page(json.loads(json.dumps(settings)), summary, rows)


def _phases(page):
    part = page.split("## How it changed")[1].split("## ")[0]
    return [line for line in part.split("\n") if line[:3].strip("| ").isdigit()]


def test_a_later_phase_only_adds_a_row():
    """What was reported after a phase never changes afterwards."""
    first, second = _phases(_page(3)), _phases(_page(12))
    assert len(first) == len(second) == 6
    assert first[0] == second[0] and "| 100% | 0% | 33% | 0% |" in first[0]
    assert first[1] == "| 2 | 12 |  |  |  |  |  |  |"
    assert "| 100% | 0% | 50% | 0% |" in second[1]


def test_a_preview_is_never_called_the_result():
    """Only the full study is."""
    assert _page(12).startswith("# Result so far: 12 of 120 incidents")
    assert "This is a preview" in _page(12)
    assert _page(120).startswith("# Result: 120 incidents")
    assert "preview" not in _page(120)
    assert "The numbers mean nothing" in _page(3, stand_in=True)


def test_both_tables_give_the_same_comparison():
    """The last phase and the planned comparison are calculated apart."""
    page = _page(12)
    gap = _phases(page)[1].split(" | ")[-1].strip(" |")
    assert gap.startswith("-50 points")
    assert f"| Main: hybrid against raw | {gap} |" in page
