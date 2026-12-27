"""Stores one incident for an experiment run, checks that it is alone, and cleans up.

Every service, the real calls between them and dated evidence go into Neo4j and
Qdrant, in a collection of their own. The graph:

    (Incident)-[:AFFECTS]->(the service users complained about)
    (Service)-[:CALLS]->(Service)
    (Service)-[:GENERATES]->(Log | Metric | Trace)

Nothing here knows the cause of the incident, so nothing can give it away. Only
facts in the dataset are written.
"""

import logging
import os
import tempfile
import uuid
from contextlib import contextmanager
from typing import Any, Iterator

from qdrant_client.models import (
    FieldCondition,
    Filter,
    FilterSelector,
    MatchValue,
    PointIdsList,
)

from app.database.neo4j_client import NEO4J_CONNECTION_ERRORS, neo4j_client
from app.database.qdrant import QDRANT_ERRORS, qdrant_client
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


def seed_incident(scenario: dict[str, Any]) -> None:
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


def teardown_benchmark_data() -> None:
    """Remove all seeded benchmark data from Neo4j and Qdrant."""
    # 1. Teardown Neo4j nodes and edges
    if neo4j_client.driver:
        try:
            neo4j_client.execute_query(
                "MATCH (n) WHERE n.is_benchmark = true DETACH DELETE n"
            )
            logger.info("Cleared all benchmark Neo4j nodes successfully")
        except (RuntimeError, OSError) as exc:
            logger.error("Failed to teardown Neo4j benchmark nodes: %s", exc)

    # 2. Teardown local fallback documents
    try:
        benchmark_doc_ids = [
            doc["id"]
            for doc in semantic_store.documents
            if doc.get("metadata", {}).get("is_benchmark") is True
        ]
        semantic_store.documents = [
            doc
            for doc in semantic_store.documents
            if doc.get("metadata", {}).get("is_benchmark") is not True
        ]
        semantic_store.persist()
        logger.info("Cleared local fallback JSON documents: %s", benchmark_doc_ids)

        # 3. Teardown Qdrant points (via payload filter and point IDs)
        if qdrant_client.client:
            for collection in qdrant_client.collection_names:
                try:
                    qdrant_client.client.delete(
                        collection_name=collection,
                        points_selector=FilterSelector(
                            filter=Filter(
                                must=[
                                    FieldCondition(
                                        key="is_benchmark",
                                        match=MatchValue(value=True),
                                    )
                                ]
                            )
                        ),
                    )
                except (RuntimeError, OSError, ValueError) as exc:
                    logger.debug(
                        "Qdrant payload filter delete on %s: %s", collection, exc
                    )

            point_ids = []
            for doc_id in benchmark_doc_ids:
                # Reconstruct point_id using same uuid5 strategy from qdrant.py
                point_uuid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"cloudgraph:{doc_id}"))
                point_ids.append(point_uuid)

            if point_ids:
                for collection in qdrant_client.collection_names:
                    try:
                        qdrant_client.client.delete(
                            collection_name=collection,
                            points_selector=PointIdsList(points=point_ids),
                        )
                    except (RuntimeError, OSError, ValueError) as exc:
                        logger.debug(
                            "Qdrant point ID delete on %s: %s", collection, exc
                        )
                logger.info("Deleted Qdrant points: %s", point_ids)
    except (RuntimeError, OSError, ValueError) as exc:
        logger.error("Failed to teardown Qdrant benchmark points: %s", exc)


def _protected_collections() -> set[str]:
    """Collections that serve real traffic and must never be purged.

    Taken from the configured product collections, not from "everything
    that is not the evaluation collection" — the latter is circular, since
    an evaluation collection misconfigured to a live name would exclude
    itself from the very set meant to protect it.
    """
    return set(qdrant_client.product_collection_names)


class SemanticStoreNotIsolatedError(RuntimeError):
    """Raised when the vector store holds evidence that is not the current
    scenario's, which would silently contaminate every retrieval condition."""


def purge_semantic_store() -> int:
    """Delete every point in the evidence collection and every local
    fallback document, returning how many vector points were removed.

    Teardown alone is not sufficient to guarantee a clean store. It deletes
    reconstructed point ids drawn from this process's in-memory document
    list, so points written by any earlier process are unreachable forever
    — and Qdrant outlives the API pod, which is restarted routinely. Points
    seeded before scenario tagging existed carry no is_benchmark flag
    either, so a predicate-based delete cannot find them. A full purge is
    the only reliable reset, and an evaluation run must start from one.
    """
    semantic_store.documents = []
    semantic_store.persist()

    removed = 0
    if not qdrant_client.connect():
        logger.warning("Qdrant unavailable; purged local fallback documents only")
        return removed

    # Eval collection only: this deletes every point it touches.
    collection = qdrant_client.eval_collection_name
    if collection in _protected_collections():
        raise RuntimeError(
            f"refusing to purge {collection!r}: it is a live evidence "
            "collection, not the dedicated evaluation one"
        )
    try:
        before = qdrant_client.client.get_collection(collection).points_count
        qdrant_client.client.delete(
            collection_name=collection,
            points_selector=FilterSelector(filter=Filter(must=[])),
            wait=True,
        )
        after = qdrant_client.client.get_collection(collection).points_count
        removed = before - after
        logger.info(
            "Purged evaluation collection %s: %s -> %s points",
            collection,
            before,
            after,
        )
    except QDRANT_ERRORS as exc:
        raise SemanticStoreNotIsolatedError(
            f"could not purge evaluation collection {collection}: {exc}"
        ) from exc
    return removed


def _require_graph() -> None:
    """Raise unless Neo4j answers a query."""
    try:
        neo4j_client.execute_query("RETURN 1 AS ok")
    except NEO4J_CONNECTION_ERRORS as exc:
        raise EvidenceUnavailableError(f"Neo4j is unavailable: {exc}") from exc


@contextmanager
def evaluation_store() -> Iterator[int]:
    """Point the shared evidence store at an empty evaluation collection.

    Inside the block, evidence is written to and read from the evaluation
    collection only, and any storage or search failure raises. The previous
    settings and local documents are restored afterwards, so a run neither
    deletes nor redirects the live application's evidence.

    Yields the number of leftover points removed before the run.
    """
    saved = {
        name: getattr(semantic_store, name)
        for name in ("collection_name", "strict", "storage_path", "documents")
    }
    with tempfile.TemporaryDirectory(prefix="cloudgraph-eval-") as folder:
        semantic_store.collection_name = qdrant_client.eval_collection_name
        semantic_store.strict = True
        semantic_store.storage_path = os.path.join(folder, "store.json")
        semantic_store.documents = []
        try:
            _require_graph()
            if not qdrant_client.ensure_collections():
                raise EvidenceUnavailableError("Qdrant is unavailable")
            yield purge_semantic_store()
        finally:
            for name, value in saved.items():
                setattr(semantic_store, name, value)


def assert_semantic_store_isolated(scenario_id: str) -> None:
    """Fail the run if the vector store holds anything but this scenario.

    Deliberately fatal rather than best-effort. Cross-scenario residue does
    not announce itself in the results — it silently inflates every
    retrieval condition and invalidates the raw-vs-hybrid ablation and the
    GPCS scores together, which is only discoverable afterwards by
    inspecting request logs. Losing a run to a loud failure is far cheaper
    than publishing a quiet one.
    """
    # Check the collection evidence is actually written to. This used to check
    # eval_collection_name; runs that wrote to another collection passed by
    # inspecting an empty one.
    collection = semantic_store.collection_name
    if not qdrant_client.connect():
        raise SemanticStoreNotIsolatedError(
            f"could not verify isolation for {scenario_id}: Qdrant is unavailable"
        )
    try:
        foreign, _ = qdrant_client.client.scroll(
            collection_name=collection,
            scroll_filter=Filter(
                must_not=[
                    FieldCondition(
                        key="scenario_id", match=MatchValue(value=scenario_id)
                    )
                ]
            ),
            limit=1,
            with_payload=False,
        )
    except QDRANT_ERRORS as exc:
        raise SemanticStoreNotIsolatedError(
            f"could not verify isolation of {collection} for {scenario_id}: {exc}"
        ) from exc

    if foreign:
        raise SemanticStoreNotIsolatedError(
            f"vector store {collection} holds evidence not belonging to {scenario_id}; "
            "every retrieval condition would be contaminated. Purge the "
            "store (app.demo.seeding.purge_semantic_store) and re-run."
        )

    assert_graph_isolated(scenario_id)


def assert_graph_isolated(scenario_id: str) -> None:
    """Fail the run if Neo4j holds benchmark nodes from another scenario.

    The graph side has the same exposure as the vector side: keyword and
    raw-context retrieval read seeded nodes, and until those queries were
    scenario-scoped the only thing keeping them honest was that teardown
    happens to delete every is_benchmark node globally. Checking it here
    means a partial teardown surfaces as a failed run rather than as
    quietly contaminated evidence.
    """
    if not neo4j_client.driver:
        return
    try:
        records = neo4j_client.execute_query(
            """
            MATCH (n)
            WHERE n.is_benchmark = true
              AND (n.scenario_id IS NULL OR n.scenario_id <> $scenario_id)
            RETURN count(n) AS foreign
            """,
            {"scenario_id": scenario_id},
        )
    except NEO4J_CONNECTION_ERRORS as exc:
        # Being unable to check is not the same as having checked. A reachable-
        # but-dead driver raises ServiceUnavailable from session.run, so failing
        # loudly keeps the guarantee: a run either verified isolation or stopped.
        raise SemanticStoreNotIsolatedError(
            f"could not verify graph isolation for {scenario_id}: {exc}"
        ) from exc

    foreign = records[0].get("foreign", 0) if records else 0
    if foreign:
        raise SemanticStoreNotIsolatedError(
            f"graph holds {foreign} benchmark nodes not belonging to "
            f"{scenario_id}; keyword and raw-context retrieval would read "
            "another incident's evidence. Tear down and re-run."
        )
