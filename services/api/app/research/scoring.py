"""Scores the diagnoses of whole-system incidents against the known answers.

No LLM does any scoring. An incident is diagnosed three times per condition; its
score is the share of those three that are right, so an incident counts once.
"""

import math
import random
import re
from statistics import fmean
from typing import Any, Iterable

from app.research.diagnosis import FAULT_KINDS

MEASURES = ("right_service", "right_fault_type", "path_found", "path_correct")
# (name, condition, compared with). The first is the main result, fixed in
# advance. The others are secondary.
COMPARISONS = (
    ("main: hybrid against raw", "hybrid", "raw"),
    ("the graph: hybrid against search", "hybrid", "search"),
    ("the team: hybrid against one LLM", "hybrid", "single"),
)
_RESAMPLES = 10_000

_READING = re.compile(
    r"^metric \S+_(?:error|latency-\d+): mean (?P<before>\S+) in the .*?, "
    r"(?P<after>\S+) in the "
)


def true_faults(answer: dict[str, Any]) -> set[tuple[str, str]]:
    """(service, fault type) of every fault that has to be found.

    For a few faults the dataset also accepts a second service, because the
    evidence cannot tell which end of the call was altered.
    """
    return {
        (service, FAULT_KINDS[fault["chaos_type"]])
        for fault in answer["faults"]
        if fault["role"] == "required"
        for service in (fault["service"], *fault.get("also_accept", ()))
    }


def not_counted(answer: dict[str, Any]) -> set[str]:
    """Services with a real fault that did not reach any other service.

    The dataset's rule is that naming one is neither right nor wrong, so it is
    skipped and the next service named is looked at.
    """
    needed = {service for service, _ in true_faults(answer)}
    return {f["service"] for f in answer["faults"] if f["role"] == "optional"} - needed


def score_diagnosis(
    diagnosis: dict[str, Any], answer: dict[str, Any]
) -> dict[str, float]:
    """Compare one diagnosis with the known answer.

    right_service      the first service named has a true fault (see not_counted)
    right_fault_type   the first fault named is a true one: service and type
    path_found         share of the true links that were named
    path_correct       share of the links named that are true (0 if none is)
    """
    skipped = not_counted(answer)
    causes = [c for c in diagnosis["root_causes"] if c["service"] not in skipped]
    first = causes[0] if causes else {"service": None, "fault_type": None}
    faults = true_faults(answer)
    named = {(step["from"], step["to"]) for step in diagnosis["propagation"]}
    links = {tuple(edge) for edge in answer["service_edges"]}
    right = len(named & links)
    return {
        "right_service": float(first["service"] in {name for name, _ in faults}),
        "right_fault_type": float((first["service"], first["fault_type"]) in faults),
        "path_found": right / len(links) if links else math.nan,
        "path_correct": right / len(named) if named else 0.0,
    }


def score_run(run: dict[str, Any], answer: dict[str, Any]) -> dict[str, float]:
    """The mean score of the repeated diagnoses of one incident."""
    scores = [score_diagnosis(d["diagnosis"], answer) for d in run["diagnoses"]]
    return {name: fmean(score[name] for score in scores) for name in MEASURES}


# --- Baselines without an LLM --------------------------------------------------


def most_worsened_services(scenario: dict[str, Any]) -> list[str]:
    """Services ordered by how much their response time or error share rose.

    Naming the first is the strongest of the simple rules tried on the tuning
    incidents, where it is right in 60 of 98. An LLM has to do better to be worth
    its cost.
    """
    rise = {service: 0.0 for service in scenario["services"]}
    for item in scenario["evidence"]:
        found = _READING.match(item["text"])
        if found:
            before, after = float(found["before"]), float(found["after"])
            size = math.log2((after + 1e-3) / (before + 1e-3))
            rise[item["service"]] = max(rise[item["service"]], size)
    return sorted(rise, key=lambda service: (-rise[service], service))


def baseline_scores(
    scenario: dict[str, Any], answer: dict[str, Any]
) -> dict[str, float]:
    """Whether each simple rule names a service with a true fault."""
    faulty = {service for service, _ in true_faults(answer)}
    skipped = not_counted(answer)
    worst = next(s for s in most_worsened_services(scenario) if s not in skipped)
    return {
        "most worsened service": float(worst in faulty),
        "symptom service": float(scenario["target_service"] in faulty),
    }


# --- Summary -------------------------------------------------------------------


def interval(values: Iterable[float], seed: int = 0) -> tuple[float, float]:
    """95% interval of a mean, by drawing the incidents again with replacement."""
    values = list(values)
    draw = random.Random(seed)
    means = sorted(
        fmean(draw.choices(values, k=len(values))) for _ in range(_RESAMPLES)
    )
    return means[int(0.025 * _RESAMPLES)], means[int(0.975 * _RESAMPLES) - 1]


def _mean(values: list[float]) -> float | None:
    values = [value for value in values if not math.isnan(value)]
    return round(fmean(values), 3) if values else None


def _claim_shares(runs: list[dict[str, Any]]) -> dict[str, Any]:
    """Share of claims per verdict, each run counting the same."""
    runs = [run for run in runs if run["claims"]]
    if not runs:
        return {"runs": 0}
    return {
        "runs": len(runs),
        **{
            verdict: _mean(
                [
                    fmean(claim["verdict"] == verdict for claim in run["claims"])
                    for run in runs
                ]
            )
            for verdict in ("supported", "contradicted", "not_enough_evidence")
        },
        "not_repeated": _mean(
            [fmean(claim["not_repeated"] for claim in run["claims"]) for run in runs]
        ),
    }


def difference(left: dict[str, float], right: dict[str, float]) -> dict[str, Any]:
    """Mean of left minus right, over the incidents that both have."""
    gaps = [left[name] - right[name] for name in sorted(left.keys() & right.keys())]
    if not gaps:
        return {}
    low, high = interval(gaps)
    return {
        "incidents": len(gaps),
        "difference": round(fmean(gaps), 3),
        "interval_95": [round(low, 3), round(high, 3)],
    }


def _compare(table: dict[str, dict[str, dict[str, Any]]]) -> dict[str, Any]:
    """Difference in "right service" for each fixed pair of conditions.

    Uses only the incidents that have both, and says how many those are.
    """
    right = {
        name: {i: run["scores"]["right_service"] for i, run in runs.items()}
        for name, runs in table.items()
    }
    found = {
        title: difference(right.get(one, {}), right.get(other, {}))
        for title, one, other in COMPARISONS
    }
    return {title: result for title, result in found.items() if result}


def summarise(
    rows: list[dict[str, Any]], baselines: dict[str, dict[str, float]]
) -> dict[str, Any]:
    """The result tables.

    rows are the runs with their scores added. baselines maps an incident to the
    scores of the simple rules.
    """
    table: dict[str, dict[str, dict[str, Any]]] = {}
    for row in rows:
        table.setdefault(row["condition"], {})[row["incident"]] = row
    conditions = {}
    for name, runs in table.items():
        found = list(runs.values())
        # The claims checked are those of the first diagnosis, so split by that.
        split = {"right": [], "wrong": []}
        for run in found:
            split["right" if run["first_is_right"] else "wrong"].append(run)
        conditions[name] = {
            "incidents": len(found),
            **{m: _mean([run["scores"][m] for run in found]) for m in MEASURES},
            "claims_when_right": _claim_shares(split["right"]),
            "claims_when_wrong": _claim_shares(split["wrong"]),
            "cost_per_incident": round(fmean(run["cost"] for run in found), 4),
            "tokens_per_incident": round(fmean(run["tokens"] for run in found)),
            "calls_per_incident": round(fmean(run["calls"] for run in found), 1),
        }
    rules = sorted({rule for scores in baselines.values() for rule in scores})
    return {
        "conditions": conditions,
        "right_service_comparisons": _compare(table),
        "baselines_right_service": {
            rule: _mean([scores[rule] for scores in baselines.values()])
            for rule in rules
        },
    }
