"""Tests for the rule that picks the incidents of the experiment."""

import importlib.util
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
_spec = importlib.util.spec_from_file_location(
    "pick_incidents", SCRIPTS / "pick_incidents.py"
)
picker = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(picker)


def _answer(system, service, kind):
    fault = {"service": service, "chaos_type": kind, "role": "required"}
    return {"system": system, "faults": [fault], "service_edges": [[service, "web"]]}


def _answers():
    """Two systems. In both, one kind of fault is far more common."""
    kinds = ["PodKill"] * 12 + ["CPUStress"] * 2 + ["NetworkDelay"] * 2
    return {
        f"{system}-{i}": _answer(system, f"service-{i % 4}", kind)
        for system in ("a", "b")
        for i, kind in enumerate(kinds)
    }


SIZES = {"a": 6, "b": 6}


def test_the_same_data_always_gives_the_same_list():
    """Whatever order the files are read in."""
    answers = _answers()
    backwards = dict(reversed(answers.items()))
    assert picker.pick(answers, SIZES, set()) == picker.pick(backwards, SIZES, set())


def test_incidents_used_in_practice_are_never_picked():
    """An incident seen while fixing problems must not count in the results."""
    answers = _answers()
    used = set(picker.pick(answers, SIZES, set()))
    study = picker.pick(answers, SIZES, used)
    assert len(study) == len(set(study)) == 12
    assert not set(study) & used


def test_it_stops_when_too_few_are_left():
    """Instead of quietly picking a smaller study."""
    with pytest.raises(SystemExit, match="a has only 16"):
        picker.pick(_answers(), {"a": 17}, set())


def test_rare_faults_are_not_lost():
    """All four rare ones are among the first seven of sixteen."""
    answers = _answers()
    first = picker.pick(answers, {"a": 7}, set())
    kinds = [answers[name]["faults"][0]["chaos_type"] for name in first]
    assert kinds.count("CPUStress") == kinds.count("NetworkDelay") == 2


def test_systems_take_turns():
    """So every phase is balanced until the smaller system runs out."""
    study = picker.pick(_answers(), {"a": 4, "b": 2}, set())
    assert [name[0] for name in study] == ["a", "b", "a", "b", "a", "a"]


def test_the_saved_study_is_unseen():
    """120 different incidents, none of them used in practice."""
    folder = Path(__file__).resolve().parents[3] / "experiment"
    study = (folder / "incidents.txt").read_text(encoding="utf-8").split()
    used = (folder / "used_in_practice.txt").read_text(encoding="utf-8").split()
    assert len(study) == len(set(study)) == sum(picker.SIZES.values()) == 120
    assert len(used) == 70 and not set(study) & set(used)


def test_incidents_that_cannot_be_scored_fairly_are_refused():
    """The three reasons, one at a time."""
    answer = _answer("a", "stock", "PodKill")
    scenario = {"target_service": "web", "services": ["stock", "web"]}
    assert picker.why_not(scenario, answer) is None
    assert picker.why_not({**scenario, "target_service": "stock"}, answer)
    assert picker.why_not({**scenario, "services": ["web"]}, answer)
    assert picker.why_not(scenario, {**answer, "service_edges": []})
