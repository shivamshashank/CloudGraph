"""Pytest configuration for the API test suite."""

import contextlib
import sys
from pathlib import Path

import pytest

API_ROOT = Path(__file__).resolve().parents[1]
if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))


@pytest.fixture(autouse=True)
def _no_retry_waits_or_live_store(monkeypatch):
    """Skip real retry waits, and let the benchmark endpoint run offline.

    The waits alone made each full-benchmark test take about 11 minutes. The
    evaluation store needs a real Neo4j and Qdrant; its own behaviour is
    covered in test_experiment_validity.py.
    """
    monkeypatch.setattr("app.research.evaluation.AGENT_STEP_RETRY_BACKOFF_SECONDS", 0)
    monkeypatch.setattr(
        "app.routers.benchmark.evaluation_store", lambda: contextlib.nullcontext(0)
    )
