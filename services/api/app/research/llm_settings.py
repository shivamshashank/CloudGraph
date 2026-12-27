"""Shared helper for reading the LLM provider/key/model saved via the
Settings UI, so research/evaluation code paths (benchmark, self-consistency)
can use whatever key the user has configured without ever needing it typed
into a chat session or an env var by hand — it only travels
UI -> Neo4j -> here -> the orchestrator request.
"""

import contextlib
import logging
from typing import Dict, Iterator, Optional

from neo4j.exceptions import Neo4jError, ServiceUnavailable

from app.database.neo4j_client import neo4j_client

logger = logging.getLogger(__name__)


_fixed: Dict[str, Optional[str]] = {}


@contextlib.contextmanager
def fixed_llm_settings(settings: Dict[str, Optional[str]]) -> Iterator[None]:
    """Use these settings instead of the stored ones, for an experiment.

    The settings saved by the user are neither read nor changed.
    """
    _fixed.update(settings)
    try:
        yield
    finally:
        _fixed.clear()


def load_stored_llm_settings() -> Dict[str, Optional[str]]:
    """Read the LLM settings saved via `POST /api/v1/settings`.

    Returns an empty dict (not raises) if unavailable — callers should
    treat missing values as "let the orchestrator fall back to its own
    server-side env vars," not as an error.
    """
    if _fixed:
        return dict(_fixed)
    try:
        records = neo4j_client.execute_query(
            """
            MATCH (s:Settings {id: "llm_settings"})
            RETURN s.provider as provider, s.api_key as api_key, s.model as model
            LIMIT 1
            """
        )
    except (RuntimeError, ValueError, Neo4jError, ServiceUnavailable) as exc:
        logger.warning("Could not read stored LLM settings: %s", exc)
        return {}
    if not records:
        return {}
    return {
        "provider": records[0].get("provider") or None,
        "api_key": records[0].get("api_key") or None,
        "model": records[0].get("model") or None,
    }
