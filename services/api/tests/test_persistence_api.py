"""Tests for backend LLM settings and live log persistence API endpoints."""

from unittest.mock import MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.database.neo4j_client import neo4j_client

client = TestClient(app)


def test_settings_endpoints(monkeypatch):
    """Test retrieving, saving, and clearing LLM settings.

    Always mocks neo4j_client.execute_query, regardless of whether a live
    Neo4j happens to be reachable — these endpoints write to a singleton
    Settings node (id="llm_settings"), the same one a developer's real
    Settings UI configuration lives in. Running this test's POST/DELETE
    for real against a live dev database previously overwrote and then
    deleted a real, live-configured provider/key/model.
    """
    mock_records = [
        {
            "provider": "openai",
            "has_key": True,
            "model": "gpt-4o-mini",
        }
    ]
    mock_execute = MagicMock(return_value=mock_records)
    monkeypatch.setattr(neo4j_client, "execute_query", mock_execute)

    # 1. Test GET settings
    response = client.get("/api/v1/settings")
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["settings"] == {
        "provider": "openai",
        "has_key": True,
        "model": "gpt-4o-mini",
    }
    assert "s.api_key as" not in mock_execute.call_args.args[0]

    # 2. Test POST settings save
    mock_execute.return_value = [{"id": "llm_settings"}]
    payload = {
        "provider": "gemini",
        "api_key": "test-key",
        "model": "gemini-1.5-flash",
    }
    response = client.post("/api/v1/settings", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "success"

    # 3. Test DELETE settings clear
    mock_execute.return_value = []
    response = client.delete("/api/v1/settings")
    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_an_empty_key_keeps_the_saved_one_for_the_same_provider_only(monkeypatch):
    """A key must never be sent to another provider."""
    saved = {"provider": "deepseek"}
    writes = []

    def execute(query, params):
        writes.append(query)
        return [{"id": "x"}] if params["provider"] == saved["provider"] else []

    monkeypatch.setattr(neo4j_client, "execute_query", execute)
    body = {"provider": "deepseek", "model": "m"}
    assert client.post("/api/v1/settings", json=body).status_code == 200
    body["provider"] = "openai"
    response = client.post("/api/v1/settings", json=body)
    assert response.status_code == 400 and "needs an API key" in response.text
    assert not any("SET s.provider" in query for query in writes)


def test_another_website_cannot_change_anything(monkeypatch):
    """A page in the visitor's browser could clear the graph before."""
    execute = MagicMock(return_value=[])
    monkeypatch.setattr(neo4j_client, "execute_query", execute)
    other = {"Origin": "https://example.com"}
    assert client.post("/api/v1/demo/reset", headers=other).status_code == 403
    assert client.delete("/api/v1/settings", headers=other).status_code == 403
    execute.assert_not_called()
    allowed = client.get("/api/v1/settings", headers=other).headers
    assert "access-control-allow-origin" not in allowed
    assert client.post("/api/v1/demo/reset").status_code == 200
    assert "NOT n:Settings" in execute.call_args.args[0]


def test_logs_endpoints(monkeypatch):
    """Test retrieving, posting, and deleting live logs history.

    Always mocks neo4j_client.execute_query — see test_settings_endpoints
    for why running this for real against a live dev database is unsafe
    (here it would bulk-delete every real LiveLog node).
    """
    mock_records = [
        {
            "timestamp": "2026-07-19 14:00:00",
            "source": "api",
            "level": "info",
            "message": "Scraped metrics successfully",
            "created_at": 1751302800,
        }
    ]
    mock_execute = MagicMock(return_value=mock_records)
    monkeypatch.setattr(neo4j_client, "execute_query", mock_execute)

    # 1. Test GET logs
    response = client.get("/api/v1/logs")
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert "logs" in response.json()

    # 2. Test POST log entry
    mock_execute.return_value = []
    payload = {
        "timestamp": "2026-07-19 14:01:00",
        "source": "api",
        "level": "error",
        "message": "Database query timeout",
    }
    response = client.post("/api/v1/logs", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "success"

    # 3. Test DELETE logs clear
    response = client.delete("/api/v1/logs")
    assert response.status_code == 200
    assert response.json()["status"] == "success"
