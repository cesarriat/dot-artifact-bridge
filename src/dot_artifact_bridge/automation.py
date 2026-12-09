"""Opt-in local policy worker. Never deploy the unauthenticated v0.4 server."""
import argparse
import json
import re
from contextlib import closing
from dot_artifact_bridge.protocol import SQLiteStore, stamp, validate

POLICY = "english-low-risk-v1"
PROJECT = "english-journey"

def eligibility(record):
    """Deterministic checks only; not a semantic quality or rights audit."""
    if record["project"] != PROJECT:
        return "project requires human review"
    if record["rights"] != {"basis": "original"}:
        return "rights require human review"
    payload = record["payload"]
    if record["kind"] == "phrasal_pack":
        if len(payload["items"]) != 10:
            return "expected ten exercises"
        for item in payload["items"]:
            if not re.fullmatch(r"[a-z]+(?: [a-z]+){1,4}", item["verb"]):
                return "unexpected verb format"
            if item["answer"] != item["verb"] or item["exercise"].count("___") != 1:
                return "answer or blank requires review"
        for key in ("exercise", "example"):
            if len({i[key].strip().casefold() for i in payload["items"]}) != 10:
                return "duplicate sentences"
        return None
    if record["kind"] == "session_summary":
        if "missed_verbs" not in payload or len(payload["missed_verbs"]) != payload["total"] - payload["correct"]:
            return "incomplete feedback"
        return None
    return "unsupported kind"

def run_policy(store, *, apply=False, limit=100, after=0):
    """Project-bound keyset page; dry run by default; atomic publication when enabled.

    Advance cursor even for exceptions, which remain pending for human review.
    A scheduled invocation starts at zero or uses the returned cursor to page.
    """
    if type(limit) is not int or not 1 <= limit <= 100 or type(after) is not int or after < 0:
        raise ValueError("invalid limit or cursor")
    actor = "policy:" + POLICY
    results = []
    cursor = after
    with closing(store.connect()) as db, db:
        db.execute("BEGIN IMMEDIATE" if apply else "BEGIN")
        rows = db.execute(
            "SELECT id FROM records WHERE project=? AND status='pending' AND ingest_seq>? ORDER BY ingest_seq LIMIT ?",
            (PROJECT, after, limit)).fetchall()
        for row in rows:
            record = store.row(db, row["id"])
            cursor = record["ingest_seq"]
            reason = None
            candidate = {k: record[k] for k in ("schema_version","project","kind","origin","payload","rights","source_url","supersedes_id") if k in record}
            try:
                identity, _ = validate(candidate)
                if identity != record["id"]:
                    reason = "content integrity mismatch"
                else:
                    reason = eligibility(record)
            except (ValueError, TypeError, KeyError):
                reason = "contract validation failed"
            if record["submitted_by"].casefold() == actor.casefold():
                reason = "reviewer cannot be submitter"
            if reason is None and record["kind"] == "session_summary":
                prior = store.row(db, record["payload"]["pack_id"])
                known = {i["verb"].strip().casefold() for i in prior["payload"]["items"]} if prior["kind"] == "phrasal_pack" else set()
                if prior["project"] != PROJECT or prior["status"] != "approved" or not known or len(known) != record["payload"]["total"] or not set(v.strip().casefold() for v in record["payload"]["missed_verbs"]) <= known:
                    reason = "invalid feedback reference"
            decision = "exception" if reason else "approved" if apply else "eligible"
            if decision == "approved":
                seq = db.execute("INSERT INTO publications(record_id) VALUES(?)", (record["id"],)).lastrowid
                db.execute("UPDATE records SET status='approved',reviewed_by=?,reviewed_at=?,publication_seq=? WHERE id=? AND status='pending'", (actor,stamp(),seq,record["id"]))
            results.append({"id": record["id"], "decision": decision, "reason": reason})
    return {"policy": POLICY, "mode": "apply" if apply else "dry-run", "next_cursor": cursor, "scanned": len(results), "results": results}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", required=True)
    p.add_argument("--apply", action="store_true", help="Explicit opt-in: approve eligible original-claimed test English content")
    p.add_argument("--limit", type=int, default=100)
    p.add_argument("--after", type=int, default=0)
    p.add_argument("--pages", type=int, default=1, help="Process up to this many keyset pages per invocation")
    args = p.parse_args()
    if not 1 <= args.pages <= 100:
        p.error("pages must be 1–100")
    store = SQLiteStore(args.db)
    cursor = args.after
    for _ in range(args.pages):
        result = run_policy(store, apply=args.apply, limit=args.limit, after=cursor)
        print(json.dumps(result, ensure_ascii=False))
        cursor = result["next_cursor"]
        if result["scanned"] < args.limit:
            break

if __name__ == "__main__":
    main()
