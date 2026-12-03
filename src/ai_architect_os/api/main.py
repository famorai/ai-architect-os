from fastapi import FastAPI

from ai_architect_os.config import settings

app = FastAPI(title="AI Architect OS", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "app": settings.app_name, "environment": settings.app_env}


@app.get("/v1/capabilities")
def capabilities() -> dict:
    return {
        "status": "scaffold",
        "orchestration": "planned: LangGraph",
        "memory": "planned: PostgreSQL + pgvector",
        "tool_execution": "disabled_by_default",
        "autonomy_level": settings.autonomy_level,
    }
