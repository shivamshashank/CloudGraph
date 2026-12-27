"""Tests for the rule that picks the incidents of experiment 4."""

import importlib.util
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
_spec = importlib.util.spec_from_file_location(
    "pick_openrca_incidents", SCRIPTS / "pick_openrca_incidents.py"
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


def test_the_same_data_always_gives_the_same_lists():
    """Whatever order the files are read in."""
    answers = _answers()
    backwards = dict(reversed(answers.items()))
    assert picker.pick(answers, 6) == picker.pick(backwards, 6)


def test_trial_and_study_never_overlap():
    """An incident seen while fixing problems must not count in the results."""
    trial, study, left = picker.pick(_answers(), 6)
    assert sorted(name[0] for name in trial) == ["a", "b"]
    assert len(study) == len(set(study)) == 12
    assert not set(trial) & set(study)
    assert left == {"a": 9, "b": 9}


def test_rare_faults_are_not_lost():
    """All four rare ones are among the first seven of sixteen."""
    answers = _answers()
    trial, study, _ = picker.pick(answers, 6)
    first = [name for name in trial + study if name.startswith("a")]
    kinds = [answers[name]["faults"][0]["chaos_type"] for name in first]
    assert kinds.count("CPUStress") == kinds.count("NetworkDelay") == 2


def test_a_larger_study_only_adds_incidents():
    """So the size can be raised after the trial without picking again."""
    small, large = picker.pick(_answers(), 4), picker.pick(_answers(), 8)
    assert small[0] == large[0]
    assert large[1][: len(small[1])] == small[1]


def test_incidents_that_cannot_be_scored_fairly_are_refused():
    """The three reasons, one at a time."""
    answer = _answer("a", "stock", "PodKill")
    scenario = {"target_service": "web", "services": ["stock", "web"]}
    assert picker.why_not(scenario, answer) is None
    assert picker.why_not({**scenario, "target_service": "stock"}, answer)
    assert picker.why_not({**scenario, "services": ["web"]}, answer)
    assert picker.why_not(scenario, {**answer, "service_edges": []})


def test_practice_rounds_never_touch_the_trial_or_study():
    """The study must stay unseen, and no practice incident is used twice."""
    answers = _answers()
    trial, study, _ = picker.pick(answers, 6)
    rounds = picker.practice(answers, 6, 4)
    names = [name for chosen in rounds for name in chosen]
    assert [len(chosen) for chosen in rounds] == [3, 3, 3, 3]
    assert len(names) == len(set(names))
    assert not set(names) & {*trial, *study}
    assert {name[0] for name in rounds[0]} == {"a", "b"}


def test_practice_stops_when_nothing_is_left():
    """Nine per system are left, so the seventh round has nothing."""
    rounds = picker.practice(_answers(), 6, 7)
    assert [len(chosen) for chosen in rounds] == [3, 3, 3, 3, 3, 3, 0]
