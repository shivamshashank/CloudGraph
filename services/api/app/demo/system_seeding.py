"""Stores a whole-system incident: every service, the real calls between them
and dated evidence. Used for the scenarios that build_openrca_scenarios.py
writes; the older single-service scenarios are stored by seeding.py.

The graph:

    (Incident)-[:AFFECTS]->(the service users complained about)
    (Service)-[:CALLS]->(Service)
    (Service)-[:GENERATES]->(Log | Metric | Trace)

Nothing here knows the cause of the incident, so nothing can give it away.
"""

import logging
from typing import Any

from app.database.neo4j_client import NEO4J_CONNECTION_ERRORS, neo4j_client
from app.dependencies import semantic_store
from app.services.semantic_store import EvidenceUnavailableError

logger = logging.getLogger(__name__)

# Evidence kind -> node label. A "call" sums up the traced calls of one link.
LABELS = {"log": "Log", "metric": "Metric", "call": "Trace"}

_SERVICES = """
UNWIND $names AS name
MERGE (s:Service {name: name, scenario_id: $scenario_id})
SET s.id = name, s.is_benchmark = true
"""
_CALLS = """
UNWIND $calls AS call
MATCH (caller:Service {name: call.caller, scenario_id: $scenario_id})
MATCH (callee:Service {name: call.callee, scenario_id: $scenario_id})
MERGE (caller)-[link:CALLS]->(callee)
SET link.requests_before = call.requests_before,
    link.requests_after = call.requests_after,
    link.is_benchmark = true
"""
_INCIDENT = """
MATCH (s:Service {name: $service, scenario_id: $scenario_id})
MERGE (i:Incident {id: $incident_id, scenario_id: $scenario_id})
SET i.title = $symptom, i.timestamp = $time, i.is_benchmark = true
MERGE (i)-[link:AFFECTS]->(s)
SET link.is_benchmark = true
"""
_EVIDENCE = """
UNWIND $items AS item
MATCH (s:Service {{name: item.service, scenario_id: $scenario_id}})
MERGE (e:{label} {{id: item.id, scenario_id: $scenario_id}})
SET e.message = item.text, e.timestamp = item.timestamp, e.is_benchmark = true,
    e.change = item.change, e.callee = item.callee
MERGE (s)-[link:GENERATES]->(e)
SET link.is_benchmark = true
"""


def is_system_scenario(scenario: dict[str, Any]) -> bool:
    """Whether the scenario describes a whole system and not one service."""
    return "calls" in scenario


def _evidence_items(scenario: dict[str, Any]) -> list[dict[str, Any]]:
    """Evidence with the ids shared by the graph and the vector store."""
    return [
        {**item, "id": f"{scenario['id']}-{number}"}
        for number, item in enumerate(scenario["evidence"])
    ]


def _seed_graph(scenario: dict[str, Any], items: list[dict[str, Any]]) -> None:
    scope = {"scenario_id": scenario["id"]}
    neo4j_client.execute_query(_SERVICES, {**scope, "names": scenario["services"]})
    neo4j_client.execute_query(_CALLS, {**scope, "calls": scenario["calls"]})
    neo4j_client.execute_query(
        _INCIDENT,
        {
            **scope,
            "service": scenario["target_service"],
            "incident_id": f"{scenario['id']}-incident",
            "symptom": scenario["query"],
            "time": scenario["investigated_at"],
        },
    )
    for kind, label in LABELS.items():
        neo4j_client.execute_query(
            _EVIDENCE.format(label=label),
            {**scope, "items": [item for item in items if item["kind"] == kind]},
        )


def seed_system_scenario(scenario: dict[str, Any]) -> None:
    """Store one incident in Neo4j and Qdrant.

    Both hold the same evidence under the same ids, so retrieval methods differ
    only in what they pick. In strict mode (see evaluation_store) any failure
    raises.
    """
    items = _evidence_items(scenario)
    try:
        _seed_graph(scenario, items)
    except NEO4J_CONNECTION_ERRORS as exc:
        if semantic_store.strict:
            raise EvidenceUnavailableError(
                f"could not seed the graph for {scenario['id']}: {exc}"
            ) from exc
        logger.error("Failed to seed Neo4j for %s: %s", scenario["id"], exc)
    for item in items:
        semantic_store.index_document(
            doc_id=item["id"],
            text=item["text"],
            metadata={
                "is_benchmark": True,
                "scenario_id": scenario["id"],
                "label": LABELS[item["kind"]],
                "name": item["service"],
                "timestamp": item["timestamp"],
                "change": item["change"],
            },
            save=False,
        )
    semantic_store.persist()
