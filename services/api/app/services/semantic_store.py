"""Semantic evidence storage backed by Qdrant with an offline file fallback."""

import hashlib
import json
import logging
import os
from typing import Any

from qdrant_client.models import FieldCondition, Filter, MatchValue

from app.database.neo4j_client import neo4j_client
from app.database.qdrant import QDRANT_ERRORS, qdrant_client
from app.services.embeddings import (
    EmbeddingUnavailable,
    HashedFallbackEmbedder,
    SentenceTransformerEmbedder,
)
from app.services.evidence_chunking import chunk_evidence


logger = logging.getLogger(__name__)


class EvidenceUnavailableError(RuntimeError):
    """Raised in strict mode when evidence could not be stored or retrieved."""


def _scenario_filter(scenario_id: str | None) -> Filter | None:
    """Qdrant filter restricting a search to one benchmark scenario.

    Returns None when no scenario is given, which is the product's normal
    unscoped behaviour — only evaluation runs pass a scenario_id.
    """
    if scenario_id is None:
        return None
    return Filter(
        must=[FieldCondition(key="scenario_id", match=MatchValue(value=scenario_id))]
    )


class SemanticVectorStore:
    """Semantic vector store implementing fallback capabilities."""

    strict = False

    def __init__(
        self,
        storage_path: str | None = None,
        embedder=None,
        vector_client=None,
    ):
        self.storage_path = storage_path or os.getenv(
            "SEMANTIC_STORE_PATH", "/tmp/cloudgraph-semantic-store.json"
        )
        self.embedder = embedder or SentenceTransformerEmbedder()
        self.fallback_embedder = HashedFallbackEmbedder()
        self.vector_client = vector_client or qdrant_client
        # Eval runs point this at a dedicated collection so wholesale purges
        # cannot reach real traffic.
        self.collection_name = os.getenv("QDRANT_COLLECTION", "evidence")
        # Evaluation runs set this. A failure then raises, rather than being
        # answered by hashed vectors or the local file store, either of which
        # would change what is being measured without saying so.
        self.strict = False
        self.documents: list[dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        if not os.path.exists(self.storage_path):
            return
        try:
            with open(self.storage_path, "r", encoding="utf-8") as handle:
                self.documents = json.load(handle).get("documents", [])
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("Could not load semantic fallback store: %s", exc)
            self.documents = []

    def persist(self) -> None:
        """Persist the in-memory document store to disk (public API)."""
        self._save()

    def _save(self) -> None:
        os.makedirs(os.path.dirname(self.storage_path) or ".", exist_ok=True)
        with open(self.storage_path, "w", encoding="utf-8") as handle:
            json.dump({"documents": self.documents}, handle)

    @staticmethod
    def _cosine_similarity(left: list[float], right: list[float]) -> float:
        if not left or not right or len(left) != len(right):
            return 0.0
        dot = sum(a * b for a, b in zip(left, right))
        left_norm = sum(a * a for a in left) ** 0.5
        right_norm = sum(b * b for b in right) ** 0.5
        if left_norm == 0 or right_norm == 0:
            return 0.0
        return dot / (left_norm * right_norm)

    def _embed(self, text: str) -> tuple[list[float], str]:
        try:
            return self.embedder.embed(text), "sentence-transformer"
        except EmbeddingUnavailable as exc:
            if self.strict:
                raise EvidenceUnavailableError(
                    f"embedding model unavailable: {exc}"
                ) from exc
            return self.fallback_embedder.embed(text), "hashed-file-fallback"

    def _build_chunk_document(
        self,
        chunk_id: str,
        chunk: str,
        doc_context: dict[str, Any],
    ) -> dict[str, Any] | None:
        """Build, embed, and return a chunk document; returns None if
        duplicate. doc_context (doc_id/metadata/evidence_type) is constant
        across every chunk of the same document — index_document computes
        it once and passes it through unchanged per chunk."""
        chunk_hash = hashlib.sha256(chunk.encode("utf-8")).hexdigest()
        existing = next(
            (item for item in self.documents if item["id"] == chunk_id), None
        )
        if existing and existing.get("hash") == chunk_hash:
            return existing
        embedding, backend = self._embed(chunk)
        chunk_metadata = {
            **doc_context["metadata"],
            "type": doc_context["evidence_type"],
            "source_id": doc_context["doc_id"],
            "embedding_backend": backend,
        }
        document = {
            "id": chunk_id,
            "text": chunk,
            "embedding": embedding,
            "metadata": chunk_metadata,
            "hash": chunk_hash,
        }
        self.documents = [item for item in self.documents if item["id"] != chunk_id]
        self.documents.append(document)
        if backend == "sentence-transformer":
            try:
                stored = self.vector_client.upsert(
                    chunk_id,
                    embedding,
                    {"id": chunk_id, "text": chunk, **chunk_metadata},
                    collection_name=self.collection_name,
                )
            except QDRANT_ERRORS as exc:
                logger.warning("Could not upsert semantic vector: %s", exc)
                stored = False
            if self.strict and not stored:
                raise EvidenceUnavailableError(
                    f"could not store vector {chunk_id!r} in {self.collection_name!r}"
                )
        return document

    def index_document(
        self,
        doc_id: str,
        text: str,
        metadata: dict[str, Any] | None = None,
        *,
        save: bool = True,
    ) -> dict[str, Any]:
        """Index a document into the local fallback store and Qdrant if possible.

        Saving rewrites the whole local file. Pass save=False when adding many
        documents, and call persist() once at the end.
        """
        metadata = dict(metadata or {})
        evidence_type = str(
            metadata.get("type") or metadata.get("label") or "evidence"
        ).lower()
        chunks = chunk_evidence(text, evidence_type, metadata)
        indexed: list[dict[str, Any]] = []
        for index, chunk in enumerate(chunks):
            chunk_id = doc_id if len(chunks) == 1 else f"{doc_id}:{index}"
            doc = self._build_chunk_document(
                chunk_id,
                chunk,
                {
                    "doc_id": doc_id,
                    "metadata": metadata,
                    "evidence_type": evidence_type,
                },
            )
            if doc:
                indexed.append(doc)
        if save:
            self._save()
        return indexed[0] if indexed else {}

    @staticmethod
    def _point_to_result(point: Any) -> dict[str, Any]:
        return {
            "id": point.payload.get("id", str(point.id)),
            "text": point.payload.get("text", ""),
            "metadata": {
                key: value
                for key, value in point.payload.items()
                if key not in {"id", "text"}
            },
            "score": float(point.score),
        }

    def _search_strict(
        self, query_embedding: list[float], limit: int, scenario_id: str | None
    ) -> list[dict[str, Any]]:
        """Search Qdrant only. A failure raises; no match returns []."""
        try:
            points = self.vector_client.search(
                query_embedding,
                limit=limit,
                query_filter=_scenario_filter(scenario_id),
                collection_name=self.collection_name,
                raise_on_error=True,
            )
        except QDRANT_ERRORS as exc:
            raise EvidenceUnavailableError(f"vector search failed: {exc}") from exc
        return [self._point_to_result(point) for point in points]

    def search(
        self, query: str, limit: int = 5, scenario_id: str | None = None
    ) -> list[dict[str, Any]]:
        """Search documents using the vector client or the fallback store.

        scenario_id restricts results to evidence seeded for that benchmark
        scenario. Passing it is mandatory for evaluation runs and is what
        makes each scenario an isolated trial: the vector collection is a
        single global namespace that outlives any one process, so an
        unscoped search returns evidence from every scenario ever seeded —
        including runs from previous deployments whose points teardown can
        no longer reach (see app/demo/seeding.py's teardown, which can only
        delete ids this process knows about). Left unscoped, that turned
        the raw-context control into "retrieve the entire accumulated
        store" and contaminated every retrieval condition.
        """
        query_embedding, backend = self._embed(query)
        if self.strict:
            return self._search_strict(query_embedding, limit, scenario_id)
        if backend == "sentence-transformer":
            try:
                points = self.vector_client.search(
                    query_embedding,
                    limit=limit,
                    query_filter=_scenario_filter(scenario_id),
                    collection_name=self.collection_name,
                )
            except QDRANT_ERRORS as exc:
                logger.warning("Could not search semantic vector store: %s", exc)
                points = []
            if points:
                return [self._point_to_result(point) for point in points]

        # Qdrant or the model is down: search local evidence. Scenario scope
        # applies here too, or the fallback reintroduces the contamination.
        scored = [
            (self._cosine_similarity(query_embedding, doc["embedding"]), doc)
            for doc in self.documents
            if (
                doc.get("metadata", {}).get("embedding_backend") == backend
                or "embedding_backend" not in doc.get("metadata", {})
            )
            and (
                scenario_id is None
                or doc.get("metadata", {}).get("scenario_id") == scenario_id
            )
        ]
        scored.sort(key=lambda item: item[0], reverse=True)
        return [
            {
                "id": document["id"],
                "text": document["text"],
                "metadata": document["metadata"],
                "score": score,
            }
            for score, document in scored[:limit]
            if score > 0.0
        ]

    def backfill_from_neo4j(self) -> int:
        """Fetch all eligible nodes from Neo4j and index them in bulk."""
        query = """
        MATCH (n)
        WHERE (n:Log OR n:Metric OR n:Incident OR n:Deployment OR n:Commit)
          AND coalesce(n.source, "") <> "ai_diagnosis"
        RETURN labels(n)[0] AS type, properties(n) AS properties
        ORDER BY coalesce(n.timestamp, n.startTime, 0)
        """
        try:
            rows = neo4j_client.execute_query(query)
        except (RuntimeError, ValueError, OSError) as exc:
            logger.warning("Could not execute Neo4j query for backfill: %s", exc)
            return 0

        count = 0
        for row in rows:
            kind = row["type"]
            props = row["properties"]
            normalized = kind.lower()
            identity = str(
                props.get("id")
                or props.get("sha")
                or props.get("name")
                or props.get("timestamp")
            )
            doc_id = f"neo4j:{kind}:{identity}"

            if normalized == "log":
                text = str(props.get("message", ""))
            elif normalized == "metric":
                text = (
                    f"metric summary {props.get('name')} "
                    f"value {props.get('value')} "
                    f"timestamp {props.get('timestamp')} "
                    f"labels {props.get('labels', '')}"
                )
                normalized = "metrics-summary"
            elif normalized == "incident":
                text = (
                    f"incident {props.get('title', '')}: "
                    f"{props.get('description', '')}; "
                    f"severity {props.get('severity', '')}; "
                    f"recommendation {props.get('recommendation', '')}"
                )
            elif normalized == "deployment":
                text = (
                    f"deployment {props.get('name', '')} "
                    f"namespace {props.get('namespace', '')} "
                    f"status {props.get('status', '')} "
                    f"timestamp {props.get('timestamp', '')}"
                )
            else:
                text = (
                    f"commit {props.get('sha', '')} "
                    f"by {props.get('author', '')}: "
                    f"{props.get('message', '')}; "
                    f"changed files {props.get('changedFiles', [])}"
                )

            if not text.strip():
                continue

            metadata = {
                "type": normalized,
                "label": kind,
                "name": props.get("name")
                or props.get("title")
                or props.get("sha")
                or identity,
                "timestamp": props.get("timestamp") or props.get("startTime"),
            }
            try:
                self.index_document(doc_id, text, metadata)
                count += 1
            except (RuntimeError, ValueError, OSError) as exc:
                logger.warning(
                    "Failed to index document %s during automatic backfill: %s",
                    doc_id,
                    exc,
                )

        logger.info(
            "Automatically backfilled %d evidence documents into semantic store", count
        )
        return count
