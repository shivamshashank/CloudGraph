"""Picks the evidence of an incident for each condition.

"raw" returns everything recorded, not ranked. "search" and "hybrid" rank the same
lines in the same way, by meaning and by how much they changed, and return the same
number. Hybrid also uses the service graph:
it follows the calls from the symptom to every service it picks, and for each call
that got worse it checks the service that was called. Any difference between the two
therefore comes from the graph.
"""

import heapq
from typing import Any, Iterable

from app.database.neo4j_client import NEO4J_CONNECTION_ERRORS, neo4j_client
from app.dependencies import semantic_store
from app.services.semantic_store import EvidenceUnavailableError

# Lines per incident, the same for search and hybrid. Was 20 in practice rounds 1-3.
EVIDENCE_LINES = 40
# A call that got worse by this much is worth a check. 1 = twice as slow.
_WORSE = 0.5
# A log line that appeared or multiplied at least this much counts as new.
_NEW_LOG = 1.0
# More lines than any incident has, so that every one of them is ranked.
_ALL = 2000
# The usual constant for joining two rankings (reciprocal rank fusion).
_FUSION = 60

_LINKS = """
MATCH (i:Incident {scenario_id: $scenario_id})-[:AFFECTS]->(symptom:Service)
MATCH (caller:Service {scenario_id: $scenario_id})-[:CALLS]->(callee:Service)
MATCH (caller)-[:GENERATES]->(call:Trace {callee: callee.name})
RETURN symptom.name AS symptom, caller.name AS caller, callee.name AS callee,
       call.id AS id, call.change AS change
ORDER BY id
"""

_EVERYTHING = """
MATCH (n {scenario_id: $scenario_id})
WHERE n.is_benchmark = true
RETURN labels(n) AS labels, properties(n) AS properties, elementId(n) AS id
ORDER BY labels, n.name, n.id
"""


def _places(values: list[float]) -> list[int]:
    """The place of each value, highest first. Equal values share a place."""
    first: dict[float, int] = {}
    for place, value in enumerate(sorted(values, reverse=True), start=1):
        first.setdefault(value, place)
    return [first[value] for value in values]


def rank_evidence(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Order lines by meaning and by size of change, each counting the same."""
    meaning = _places([hit["score"] for hit in hits])
    change = _places([hit["metadata"]["change"] for hit in hits])
    joined = [1 / (_FUSION + a) + 1 / (_FUSION + b) for a, b in zip(meaning, change)]
    order = sorted(range(len(hits)), key=lambda i: (-joined[i], str(hits[i]["id"])))
    return [hits[i] for i in order]


def paths_from_symptom(links: Iterable[dict[str, Any]]) -> dict[str, list[str]]:
    """For every service, the calls that lead to it from the symptom service.

    Calls that got worse count as shorter, so a path follows the trouble where it
    can. The answer is not used.
    """
    onward: dict[str, list[tuple[str, float, str]]] = {}
    symptom = None
    for link in links:
        symptom = link["symptom"]
        length = 1 / (1 + link["change"])
        onward.setdefault(link["caller"], []).append(
            (link["callee"], length, link["id"])
        )
    if symptom is None:
        return {}
    paths: dict[str, list[str]] = {}
    waiting: list[tuple[float, str, list[str]]] = [(0.0, symptom, [])]
    while waiting:
        length, service, path = heapq.heappop(waiting)
        if service in paths:
            continue
        paths[service] = path
        for callee, extra, call in onward.get(service, []):
            if callee not in paths:
                heapq.heappush(waiting, (length + extra, callee, [*path, call]))
    return paths


def checks_of_calls(
    links: Iterable[dict[str, Any]], ranked: list[dict[str, Any]]
) -> dict[str, list[str]]:
    """For every call that got worse, the lines that show if the callee is to blame.

    They are the callee's own response time, errors and CPU (or that its CPU is not
    reported any more), the healthiest call it got from another service, and its
    newest kind of log line. If all of that is fine, the trouble is between the two
    or with the caller. Ranking by size of change
    drops exactly these lines, because nothing changed in them.

    A call that just went quiet is not checked. Nobody asked the callee anything, so
    that says nothing about it, and there can be dozens when users give up.
    """
    links = list(links)
    quiet = {hit["id"] for hit in ranked if hit["text"].endswith("none after")}
    readings = {hit["text"].split(":")[0]: hit["id"] for hit in ranked}
    logs: dict[str, tuple[float, str]] = {}
    for hit in ranked:
        about = hit["metadata"]
        if hit["text"].startswith("log ") and about["change"] >= _NEW_LOG:
            best = logs.get(about["name"])
            if best is None or about["change"] > best[0]:
                logs[about["name"]] = (about["change"], hit["id"])
    checks = {}
    for link in links:
        if link["change"] < _WORSE or link["id"] in quiet:
            continue
        callee = link["callee"]
        lines = [
            readings.get(f"metric {callee}_{reading}")
            for reading in ("latency-90", "error", "cpu")
        ]
        lines.append(readings.get(f"service {callee}"))
        others = [
            (other["change"], other["id"])
            for other in links
            if other["callee"] == callee and other["caller"] != link["caller"]
        ]
        lines += [min(others)[1] if others else None, logs.get(callee, (0, None))[1]]
        checks[link["id"]] = [line for line in lines if line]
    return checks


def add_from_graph(
    ranked: list[dict[str, Any]],
    paths: dict[str, list[str]],
    checks: dict[str, list[str]],
    limit: int,
) -> list[dict[str, Any]]:
    """The first lines, each with its path from the symptom and its checks."""
    lines = {hit["id"]: hit for hit in ranked}
    picked: dict[str, dict[str, Any]] = {}
    for hit in ranked:
        if len(picked) >= limit:
            break
        for name in [hit["id"], *paths.get(hit["metadata"]["name"], [])]:
            for line in [name, *checks.get(name, [])]:
                picked.setdefault(line, lines[line])
    return list(picked.values())[:limit]


def _all_lines(scenario: dict[str, Any]) -> list[dict[str, Any]]:
    """Every line of the incident, with its closeness in meaning to the symptom."""
    hits = semantic_store.search(
        scenario["query"], limit=_ALL, scenario_id=scenario["id"]
    )
    if len(hits) != len(scenario["evidence"]):
        raise EvidenceUnavailableError(
            f"{len(hits)} of {len(scenario['evidence'])} lines found "
            f"for {scenario['id']}"
        )
    return hits


def raw_evidence(scenario: dict[str, Any]) -> list[dict[str, Any]]:
    """The "raw" condition: everything stored for the incident, not ranked."""
    try:
        nodes = neo4j_client.execute_query(_EVERYTHING, {"scenario_id": scenario["id"]})
    except NEO4J_CONNECTION_ERRORS as exc:
        raise EvidenceUnavailableError(f"could not read the evidence: {exc}") from exc
    found = sum("message" in node["properties"] for node in nodes)
    if found != len(scenario["evidence"]):
        raise EvidenceUnavailableError(
            f"{found} of {len(scenario['evidence'])} lines stored for {scenario['id']}"
        )
    return [dict(node) for node in nodes]


def search_evidence(
    scenario: dict[str, Any], limit: int = EVIDENCE_LINES
) -> list[dict[str, Any]]:
    """The "search only" condition: no graph."""
    return rank_evidence(_all_lines(scenario))[:limit]


def hybrid_evidence(
    scenario: dict[str, Any], limit: int = EVIDENCE_LINES
) -> list[dict[str, Any]]:
    """The "hybrid" condition: the same ranking, joined up through the graph."""
    try:
        links = neo4j_client.execute_query(_LINKS, {"scenario_id": scenario["id"]})
    except NEO4J_CONNECTION_ERRORS as exc:
        raise EvidenceUnavailableError(f"could not read the links: {exc}") from exc
    if not links and scenario["calls"]:
        raise EvidenceUnavailableError(f"no links stored for {scenario['id']}")
    ranked = rank_evidence(_all_lines(scenario))
    return add_from_graph(
        ranked, paths_from_symptom(links), checks_of_calls(links, ranked), limit
    )
