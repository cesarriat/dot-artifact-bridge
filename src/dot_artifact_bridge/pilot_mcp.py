"""Private, synthetic-only stdio pilot. Never attach a production database.

The tunnel controls access. The tools have no review, shell, HTTP or file access.
A local operator reviews candidates separately. This is NOT an MCP Events server.
"""
import argparse
import json
import re
from pathlib import Path

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from .protocol import SQLiteStore

PROJECT = "english-journey"
CHALLENGE = re.compile(r"BRIDGE-[a-f0-9]{16}", re.ASCII)
ID = re.compile(r"[a-f0-9]{64}", re.ASCII)
TITLE_PREFIX = "Synthetic connection test "
ITEM = {"verb": "follow up", "meaning_es": "hacer seguimiento",
        "example": "We will follow up tomorrow.",
        "exercise": "Please ___ after the fictional demo.", "answer": "follow up"}
MAX_CANDIDATES = 100


def pack_candidate(challenge):
    if not isinstance(challenge, str) or not CHALLENGE.fullmatch(challenge):
        raise ValueError("Use a synthetic BRIDGE- challenge with 16 lowercase hex digits")
    return {"schema_version": "0.3", "project": PROJECT, "kind": "phrasal_pack",
            "origin": "synthetic-mcp-pilot", "rights": {"basis": "synthetic"},
            "payload": {"title": TITLE_PREFIX + challenge, "items": [dict(ITEM)]}}


def is_pilot(record):
    if record["project"] != PROJECT or record["origin"] != "synthetic-mcp-pilot" or record["rights"] != {"basis": "synthetic"}:
        return False
    if record["kind"] == "phrasal_pack":
        title = record["payload"].get("title", "")
        return title.startswith(TITLE_PREFIX) and bool(CHALLENGE.fullmatch(title[len(TITLE_PREFIX):])) and record["payload"]["items"] == [ITEM]
    if record["kind"] == "session_summary":
        p = record["payload"]
        return bool(ID.fullmatch(p.get("pack_id", ""))) and p == {"pack_id": p["pack_id"], "correct": 0, "total": 1, "missed_verbs": ["follow up"]}
    return False


def open_store(directory):
    directory = Path(directory).expanduser().resolve()
    directory.mkdir(parents=True, exist_ok=True)
    # This intentionally does not take an arbitrary database file.
    return SQLiteStore(directory / "bridge-synthetic-pilot.sqlite3")


def safe_published(store, record_id):
    if not isinstance(record_id, str) or not ID.fullmatch(record_id):
        raise ValueError("Invalid record ID")
    record = store.published_record(record_id)
    if not is_pilot(record):
        raise LookupError("Synthetic pilot record not found")
    return record


def submit(store, candidate):
    from .protocol import validate
    from contextlib import closing
    identity, data = validate(candidate)
    with closing(store.connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        existing = db.execute("SELECT id FROM records WHERE id=?", (identity,)).fetchone()
        if not existing and db.execute("SELECT COUNT(*) FROM records").fetchone()[0] >= MAX_CANDIDATES:
            raise ValueError("Synthetic pilot capacity reached")
        record = store._submit_validated(db, candidate, "synthetic-mcp-agent", identity, data)
        if not is_pilot(record):
            raise ValueError("Existing record is not a pilot record")
        return {k: record[k] for k in ("id", "status", "publication_seq")}


def make_server(store):
    server = FastMCP("Dot Artifact Bridge — synthetic pilot")
    read = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
    write = ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=True, openWorldHint=False)

    @server.tool(annotations=read)
    def server_info() -> dict[str, object]:
        """Report the private synthetic pilot mode."""
        return {"version": "0.5-pilot", "project": PROJECT, "synthetic_only": True,
                "human_review_required": True, "events_enabled": False}

    @server.tool(annotations=write)
    def propose_demo_pack(challenge: str) -> dict[str, object]:
        """Propose one fixed fictional exercise using a BRIDGE- + 16 lowercase hex challenge. Cannot approve it."""
        return submit(store, pack_candidate(challenge))

    @server.tool(annotations=read)
    def list_demo_publications(after: int = 0) -> list[dict[str, object]]:
        """Read only approved synthetic records. Use publication_seq as the next cursor."""
        return [{k: r[k] for k in ("id", "kind", "publication_seq", "payload", "content_hash")}
                for r in store.published(PROJECT, after, 20) if is_pilot(r)]

    @server.tool(annotations=read)
    def get_demo_record(record_id: str) -> dict[str, object]:
        """Read one approved synthetic record, not real learning results."""
        r = safe_published(store, record_id)
        return {k: r[k] for k in ("id", "kind", "publication_seq", "payload", "content_hash")}

    @server.tool(annotations=write)
    def submit_demo_feedback(pack_id: str) -> dict[str, object]:
        """Submit fixed fictional 0/1 feedback for an approved synthetic pack. Never send personal results."""
        pack = safe_published(store, pack_id)
        if pack["kind"] != "phrasal_pack":
            raise ValueError("Expected an approved synthetic pack")
        candidate = {"schema_version": "0.3", "project": PROJECT, "kind": "session_summary",
                     "origin": "synthetic-mcp-pilot", "rights": {"basis": "synthetic"},
                     "payload": {"pack_id": pack_id, "correct": 0, "total": 1, "missed_verbs": ["follow up"]}}
        return submit(store, candidate)

    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True, help="A dedicated local directory for synthetic data only")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("serve")
    sub.add_parser("pending")
    review = sub.add_parser("review")
    review.add_argument("record_id")
    review.add_argument("decision", choices=["approve", "reject"])
    args = parser.parse_args()
    store = open_store(args.directory)
    if args.action == "serve":
        make_server(store).run(transport="stdio")
    elif args.action == "pending":
        print(json.dumps([r for r in store.pending(PROJECT, limit=100) if is_pilot(r)], indent=2, ensure_ascii=False))
    else:
        record = next((r for r in store.pending(PROJECT, limit=100) if r["id"] == args.record_id and is_pilot(r)), None)
        if record is None:
            parser.error("No matching synthetic pending record")
        print(json.dumps(record, indent=2, ensure_ascii=False))
        if input("Type YES to confirm local human review: ") != "YES":
            parser.error("Review not confirmed")
        print(json.dumps(store.review(record["id"], args.decision == "approve", "local-human-reviewer"), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
