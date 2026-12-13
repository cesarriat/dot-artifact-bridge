"""Private v0.7 pilot. Use a fresh owner-only directory and one worker."""
import argparse
import os
import time

from .event_pilot import Pilot, create_app, encode
from .events import event_definition, feedback_event
from .pilot_mcp import PROJECT, is_pilot, pack_candidate, safe_published, submit
from .protocol import SQLiteStore


class ReviewStore(SQLiteStore):
    def on_publication(self, db, record):
        if record["kind"] != "session_summary":
            return
        if not is_pilot(record) or not is_pilot(self.row(db, record["payload"]["pack_id"])):
            raise ValueError("Synthetic pilot only")
        event = feedback_event(record)
        db.execute("INSERT INTO events VALUES(?,?)", (event["eventId"], encode(event)))
        now = time.time()
        return db.execute("INSERT INTO outbox(sub,event,next) SELECT id,?,? FROM subscriptions WHERE expires>?",
                   (event["eventId"], now, now)).rowcount


class SubscriptionRequired(ValueError):
    """A connected review must enqueue exactly one delivery or roll back."""


class ConnectedReviewStore(ReviewStore):
    def on_publication(self, db, record):
        if record["kind"] != "session_summary":
            raise SubscriptionRequired("Use approve for packs. This action requires a pending summary.")
        queued = super().on_publication(db, record)
        # Check inside the same BEGIN IMMEDIATE as publication, after human confirmation.
        if queued != 1:
            raise SubscriptionRequired("Expected one active subscription. Summary remains pending.")


def tool(name, description, key, pattern, read=True):
    return {"name": name, "description": description,
            "inputSchema": {"type": "object", "properties": {key: {"type": "string", "pattern": pattern}},
                            "required": [key], "additionalProperties": False},
            "annotations": {"readOnlyHint": read, "destructiveHint": False,
                            "idempotentHint": True, "openWorldHint": False}}


class PublicationPilot(Pilot):
    definition = event_definition()
    filters = {"project": PROJECT}
    version = "0.7-publication-pilot"
    filename = "bridge-synthetic-pilot.sqlite3"

    def __init__(self, directory, **kwargs):
        super().__init__(directory, **kwargs)
        self.store = ReviewStore(self.path)

    def emit(self, challenge):
        raise ValueError("Only local approval creates an event")

    def rpc(self, request):
        response = super().rpc(request)
        if not response:
            return response
        if request["method"] == "tools/list":
            response["result"]["tools"].extend([
                tool("get_demo_record", "Read an approved synthetic record", "record_id", "^[a-f0-9]{64}$"),
                tool("propose_demo_pack", "Propose a fixed synthetic pack for review", "challenge",
                     "^BRIDGE-[a-f0-9]{16}$", False)])
        if request["method"] != "tools/call" or not isinstance(request.get("params"), dict):
            return response
        p = request["params"]
        args = p.get("arguments", {})
        if not isinstance(args, dict):
            return response
        try:
            if p.get("name") == "get_demo_record" and set(args) == {"record_id"}:
                value = safe_published(self.store, args["record_id"])
                value = {k: value[k] for k in ("id","kind","publication_seq","payload","content_hash")}
            elif p.get("name") == "propose_demo_pack" and set(args) == {"challenge"}:
                value = submit(self.store, pack_candidate(args["challenge"]))
            else:
                return response
        except (LookupError, ValueError, TypeError):
            return {**response, "error": {"code": -32602, "message": "Invalid or unavailable record"}}
        return {"jsonrpc": "2.0", "id": request["id"], "result": {
            "content": [{"type": "text", "text": encode(value)}], "structuredContent": value}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True)
    parser.add_argument("action", choices=["serve", "status", "pending", "approve", "approve-notify", "reject"])
    parser.add_argument("record_id", nargs="?")
    args = parser.parse_args()
    hosts = os.getenv("BRIDGE_EVENTS_CALLBACK_HOSTS", "").lower().split(",")
    pilot = PublicationPilot(args.directory, allowed_hosts=[h.strip() for h in hosts if h.strip()])
    if args.action == "serve":
        import uvicorn
        uvicorn.run(create_app(pilot, 8767), host="127.0.0.1", port=8767,
                    access_log=False, proxy_headers=False, log_level="warning")
    elif args.action == "status":
        print(encode(pilot.status()))
    else:
        rows = [r for r in pilot.store.pending(PROJECT, limit=100) if is_pilot(r)]
        if args.action == "pending":
            print(encode(rows))
            return
        row = next((r for r in rows if r["id"] == args.record_id), None)
        if not row:
            parser.error("No matching synthetic pending record")
        print(encode(row))
        connected = args.action == "approve-notify"
        if connected and (row["kind"] != "session_summary" or pilot.status()["active_subscriptions"] != 1):
            parser.error("Need a pending summary and exactly one active subscription. No change made.")
        if args.action == "approve" and row["kind"] == "session_summary" and not pilot.status()["active_subscriptions"]:
            print("No active subscription. No notification will be queued.")
        if input(f"Type YES to {args.action} locally: ") != "YES":
            parser.error("Cancelled")
        store = ConnectedReviewStore(pilot.path) if connected else pilot.store
        try:
            result = store.review(row["id"], args.action in {"approve", "approve-notify"}, "local-human-reviewer")
        except SubscriptionRequired as exc:
            parser.error(str(exc))
        print(encode(result))


if __name__ == "__main__":
    main()
