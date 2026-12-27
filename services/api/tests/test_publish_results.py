"""Tests for the results page data: the real study and nothing else."""

import csv
import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
_spec = importlib.util.spec_from_file_location(
    "publish_results", SCRIPTS / "publish_results.py"
)
publisher = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(publisher)

METHODS = ("none", "raw", "search", "hybrid", "single")


def _study(folder, settings=None, summary=None):
    names = [f"orca-{n}" for n in range(120)]
    base = {"stand_in": False, "incidents": names, "conditions": list(METHODS)}
    base |= {"model": "m", "phases": [{"started": "today"}], **(settings or {})}
    result = {name: {"right_service": 0.5} for name in METHODS}
    total = {"stand_in": False, "runs_missing": 0, "total_cost": 3.2}
    total |= {"conditions": result, "right_service_comparisons": {"a": 1}}
    total |= {"baselines_right_service": {"rule": 0.4}, **(summary or {})}
    (folder / "settings.json").write_text(json.dumps(base))
    (folder / "summary.json").write_text(json.dumps(total))
    with (folder / "scores.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["incident", "system", "faults", "condition", "right_service"])
        writer.writerows([n, "hs", "cpu", m, 1 / 3] for n in names for m in METHODS)


def test_the_page_gets_the_saved_numbers(tmp_path):
    """Copied, not calculated."""
    _study(tmp_path)
    page = publisher.collect(tmp_path)
    assert list(page["methods"]) == list(METHODS) and len(page["incidents"]) == 120
    assert page["methods"]["raw"] == {"right_service": 0.5}
    assert page["incidents"][0]["right_service"]["hybrid"] == pytest.approx(1 / 3)


@pytest.mark.parametrize(
    ("settings", "summary", "why"),
    [
        ({"stand_in": True}, {}, "rehearsal"),
        ({}, {"runs_missing": 2}, "2 runs are missing"),
        ({"incidents": ["orca-1"]}, {}, "not the final study"),
        ({"conditions": ["raw", "hybrid"]}, {}, "not the final study"),
    ],
)
def test_anything_else_is_refused(tmp_path, settings, summary, why):
    """Practice numbers must not look like a result."""
    _study(tmp_path, settings, summary)
    with pytest.raises(SystemExit, match=why):
        publisher.collect(tmp_path)
