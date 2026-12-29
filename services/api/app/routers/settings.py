"""Settings routes for LLM provider credentials and model configurations."""

from fastapi import APIRouter, HTTPException

from app.database.neo4j_client import neo4j_client
from app.schemas import SettingsPayload

router = APIRouter()


@router.get("/api/v1/settings")
def get_settings():
    """The saved provider and model, and whether a key is saved. Never the key."""
    try:
        query = """
        MATCH (s:Settings {id: "llm_settings"})
        RETURN s.provider as provider, s.model as model,
               coalesce(s.api_key, "") <> "" as has_key
        LIMIT 1
        """
        records = neo4j_client.execute_query(query)
        if records:
            return {
                "status": "success",
                "settings": {
                    "provider": records[0]["provider"] or "",
                    "has_key": bool(records[0]["has_key"]),
                    "model": records[0]["model"] or "",
                },
            }
        return {"status": "success", "settings": {}}
    except (RuntimeError, ValueError, KeyError, TypeError, AttributeError) as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@router.post("/api/v1/settings")
def save_settings(payload: SettingsPayload):
    """Save LLM settings to Neo4j.

    Without a key, the saved one is kept, but only for the same provider. It must
    not be sent to another one.
    """
    try:
        if not payload.api_key:
            saved = neo4j_client.execute_query(
                """
                MATCH (s:Settings {id: "llm_settings", provider: $provider})
                WHERE s.api_key <> ""
                SET s.model = $model
                RETURN s.id as id
                """,
                {"provider": payload.provider, "model": payload.model},
            )
            if not saved:
                raise HTTPException(
                    status_code=400, detail="This provider needs an API key"
                )
            return {"status": "success"}
        query = """
        MERGE (s:Settings {id: "llm_settings"})
        SET s.provider = $provider,
            s.api_key = $api_key,
            s.model = $model
        RETURN s.id as id
        """
        neo4j_client.execute_query(
            query,
            {
                "provider": payload.provider,
                "api_key": payload.api_key,
                "model": payload.model,
            },
        )
        return {"status": "success"}
    except (RuntimeError, ValueError, KeyError, TypeError, AttributeError) as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@router.delete("/api/v1/settings")
def clear_settings():
    """Clear LLM settings from Neo4j."""
    try:
        query = """
        MATCH (s:Settings {id: "llm_settings"})
        DETACH DELETE s
        """
        neo4j_client.execute_query(query)
        return {"status": "success"}
    except (RuntimeError, ValueError, KeyError, TypeError, AttributeError) as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
