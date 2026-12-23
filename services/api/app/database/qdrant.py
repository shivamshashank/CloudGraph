"""Offline-safe Qdrant connection and collection lifecycle management."""

import logging
import os
import uuid
from typing import Any, Sequence

import httpx
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from qdrant_client.http.exceptions import ApiException, UnexpectedResponse

logger = logging.getLogger(__name__)

# Specific exception tuple covering all connection, HTTP, and API errors
QDRANT_ERRORS = (
    ValueError,
    TypeError,
    ConnectionError,
    OSError,
    RuntimeError,
    httpx.HTTPError,
    UnexpectedResponse,
    ApiException,
)


# One additional attribute caches collections after lazy startup recovery, so
# high-volume telemetry does not issue a collection-exists request per point.
# pylint: disable=too-many-instance-attributes
class QdrantClientWrapper:
    """Lazy, offline-safe access to the CloudGraph Qdrant instance."""

    def __init__(self, client_factory=QdrantClient):
        self._url_params = {
            "host": os.getenv("QDRANT_HOST", "localhost"),
            "port": int(os.getenv("QDRANT_PORT", "6333")),
            "api_key": os.getenv("QDRANT_API_KEY"),
            "timeout": float(os.getenv("QDRANT_TIMEOUT", "2.0")),
        }
        self.vector_size = int(os.getenv("QDRANT_VECTOR_SIZE", "384"))
        # Product collections, tracked separately because the eval collection is
        # appended below. "Never purge" comes from config, so a misconfigured
        # eval name cannot exempt itself from its own guard.
        self.product_collection_names = tuple(
            name.strip()
            for name in os.getenv("QDRANT_COLLECTIONS", "evidence").split(",")
            if name.strip()
        )
        # The only collection evaluation code may purge; runs seed wholesale.
        self.eval_collection_name = os.getenv("QDRANT_EVAL_COLLECTION", "evidence_eval")
        self.collection_names = self.product_collection_names
        if self.eval_collection_name not in self.collection_names:
            self.collection_names = self.collection_names + (self.eval_collection_name,)
        self._client_factory = client_factory
        self.client: QdrantClient | None = None
        self._known_collections: set[str] = set()

    def connect(self) -> bool:
        """Connect to Qdrant, returning False instead of raising offline errors."""
        if self.client is not None:
            return True

        try:
            client = self._client_factory(
                host=self._url_params["host"],
                port=self._url_params["port"],
                api_key=self._url_params["api_key"],
                timeout=self._url_params["timeout"],
                check_compatibility=False,
            )
            client.get_collections()
            self.client = client
            return True
        except QDRANT_ERRORS as exc:
            self.client = None
            logger.warning(
                "Qdrant is unavailable at %s:%s; vector retrieval is disabled: %s",
                self._url_params["host"],
                self._url_params["port"],
                exc,
            )
            return False

    def close(self) -> None:
        """Close the Qdrant connection cleanly."""
        if self.client is not None:
            try:
                self.client.close()
            except QDRANT_ERRORS as exc:
                logger.warning("Failed to close the Qdrant client cleanly: %s", exc)
            finally:
                self.client = None

    def ensure_collections(self) -> bool:
        """Create configured collections when absent; remain safe when offline."""
        if not self.connect():
            return False

        try:
            for collection_name in self.collection_names:
                self._ensure_collection(collection_name)
            return True
        except QDRANT_ERRORS as exc:
            logger.warning(
                "Could not initialize Qdrant collections; "
                "vector retrieval is disabled: %s",
                exc,
            )
            self.client = None
            return False

    def _ensure_collection(self, collection_name: str) -> None:
        """Create one collection on demand after Qdrant becomes reachable."""
        if collection_name in self._known_collections:
            return
        if not self.client.collection_exists(collection_name):
            self.client.create_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(
                    size=self.vector_size,
                    distance=Distance.COSINE,
                ),
            )
            logger.info("Created Qdrant collection %s", collection_name)
        self._known_collections.add(collection_name)

    def search(  # pylint: disable=too-many-arguments
        self,
        query_vector: Sequence[float],
        *,
        collection_name: str = "evidence",
        limit: int = 10,
        query_filter: Any = None,
        raise_on_error: bool = False,
    ) -> list[Any]:
        """Return nearest points, or an empty list whenever Qdrant is offline.

        raise_on_error makes a failure an exception instead, so evaluation runs
        can tell "no match" from "the search did not work".
        """
        if not self.connect():
            if raise_on_error:
                raise ConnectionError("Qdrant is unavailable")
            return []

        try:
            # Creating a missing collection here would turn an error into "no
            # match", which raise_on_error exists to prevent.
            if not raise_on_error:
                self._ensure_collection(collection_name)
            response = self.client.query_points(
                collection_name=collection_name,
                query=list(query_vector),
                query_filter=query_filter,
                limit=limit,
            )
            return list(response.points)
        except QDRANT_ERRORS as exc:
            self._known_collections.discard(collection_name)
            self.client = None
            if raise_on_error:
                raise
            logger.warning("Qdrant search failed; returning no vector results: %s", exc)
            return []

    def upsert(
        self,
        doc_id: str,
        vector: Sequence[float],
        payload: dict[str, Any],
        *,
        collection_name: str = "evidence",
    ) -> bool:
        """Store one evidence vector, returning False when Qdrant is offline."""
        if not self.connect():
            return False
        try:
            self._ensure_collection(collection_name)
            point_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"cloudgraph:{doc_id}"))
            self.client.upsert(
                collection_name=collection_name,
                points=[PointStruct(id=point_id, vector=list(vector), payload=payload)],
                wait=True,
            )
            return True
        except QDRANT_ERRORS as exc:
            logger.warning(
                "Qdrant upsert failed; evidence remains in file fallback: %s", exc
            )
            self._known_collections.discard(collection_name)
            self.client = None
            return False


qdrant_client = QdrantClientWrapper()
