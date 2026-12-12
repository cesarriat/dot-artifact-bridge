"""Local REST/MCP facade for v0.3; never expose this demo to the Internet."""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from dot_artifact_bridge.dashboard import render_dashboard
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from dot_artifact_bridge.protocol import SQLiteStore

def store():
    return SQLiteStore(os.getenv("BRIDGE_V03_DB", "bridge-v03.sqlite3"))

def checked(fn, *args):
    try:
        return fn(*args)
    except (ValueError, TypeError, LookupError) as exc:
        raise HTTPException(422, str(exc)) from exc

def propose(candidate: dict) -> dict:
    """Submit untrusted candidates. Cannot approve."""
    result = store().submit(candidate, "mcp-agent")
    return {k:result[k] for k in ("id", "status", "ingest_seq")}

def published_metadata(project: str, after: int = 0, limit: int = 10) -> list[dict]:
    """Approved metadata only; use REST for full payloads."""
    return [{k:r[k] for k in ("id","project","kind","publication_seq","content_hash")}
            for r in store().published(project,after,min(limit,20))]

def create_app():
    mcp = FastMCP("Dot Artifact Bridge v0.9 alpha", stateless_http=True, json_response=True)
    mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=True, openWorldHint=False))(propose)
    mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=False))(published_metadata)
    mcp_app = mcp.streamable_http_app()

    @asynccontextmanager
    async def lifespan(app):
        store()
        async with mcp.session_manager.run():
            yield

    app = FastAPI(title="Dot Artifact Bridge v0.9 alpha (local only)", lifespan=lifespan)

    @app.post("/v3/candidates")
    def submit(candidate: dict):
        return checked(store().submit, candidate, "rest-agent")

    @app.post("/v3/review/{record_id}")
    def review(record_id: str, approved: bool):
        # Local trusted CLI/operator only. No identity authentication is implemented.
        return checked(store().review, record_id, approved, "local-operator")

    @app.get("/v3/published")
    def published(project: str, after: int = 0, limit: int = 20):
        return checked(store().published, project, after, limit)

    @app.get("/health")
    def health():
        return {"status": "ok", "version": "0.9.0a1", "mode": "local-only"}

    @app.post("/v3/candidates/batch")
    def batch(candidates: list[dict]):
        return checked(store().submit_batch, candidates, "rest-agent")

    @app.get("/v3/pending")
    def pending(project: str, after: int = 0, limit: int = 20):
        return checked(store().pending, project, after, limit)

    @app.get("/v3/published/{record_id}")
    def published_record(record_id: str):
        return checked(store().published_record, record_id)

    @app.get("/dashboard", response_class=HTMLResponse)
    def dashboard():
        return render_dashboard(store())

    app.mount("/", mcp_app)
    return app

app = create_app()
