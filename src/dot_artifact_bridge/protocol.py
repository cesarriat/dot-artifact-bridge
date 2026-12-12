"""v0.3 experimental, project-neutral contract and deterministic local store."""
import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from typing import Protocol
from urllib.parse import urlsplit

VERSION = "0.3"
MAX_BYTES = 32000

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

def stamp():
    return datetime.now(timezone.utc).isoformat()

def fields(obj, required, optional=()):
    if not isinstance(obj, dict) or not set(required) <= obj.keys() or obj.keys() - set(required) - set(optional):
        raise ValueError("missing or unknown fields")

def string(value, limit=500):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError("invalid text")
    return value.strip()

def https_url(value):
    parts = urlsplit(string(value, 2000))
    if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
        raise ValueError("HTTPS URL without credentials required")

def phrasal_pack(p):
    fields(p, ("title", "items"))
    string(p["title"])
    if not isinstance(p["items"], list) or not 1 <= len(p["items"]) <= 10:
        raise ValueError("1–10 entries required")
    verbs = set()
    for item in p["items"]:
        fields(item, ("verb", "meaning_es", "example", "exercise", "answer"))
        for value in item.values():
            string(value, 1000)
        verb = item["verb"].strip().casefold()
        if verb in verbs:
            raise ValueError("duplicate verb")
        verbs.add(verb)

def session_summary(p):
    fields(p, ("pack_id", "correct", "total"), ("missed_verbs",))
    string(p["pack_id"], 64)
    if type(p["correct"]) is not int or type(p["total"]) is not int or not 0 <= p["correct"] <= p["total"] <= 10 or p["total"] == 0:
        raise ValueError("invalid score")
    if "missed_verbs" in p:
        missed = p["missed_verbs"]
        if not isinstance(missed, list) or len(missed) != p["total"] - p["correct"]:
            raise ValueError("missed verbs must match score")
        normalized = [string(v, 1000).casefold() for v in missed]
        if len(set(normalized)) != len(normalized):
            raise ValueError("duplicate missed verb")

def legal_fixture(p):
    fields(p, ("title", "document_ref", "evidence", "synthetic"))
    if p["synthetic"] is not True:
        raise ValueError("Arandu v0.3 accepts synthetic fixtures only")
    for k in ("title", "document_ref", "evidence"):
        string(p[k], 2000)

KINDS = {("english-journey", "phrasal_pack"): phrasal_pack,
         ("english-journey", "session_summary"): session_summary,
         ("arandu", "legal_fixture"): legal_fixture}

def validate(candidate):
    fields(candidate, ("schema_version", "project", "kind", "origin", "payload", "rights"),
           ("source_url", "supersedes_id"))
    if candidate["schema_version"] != VERSION:
        raise ValueError("unsupported schema version")
    for k in ("project", "kind", "origin"):
        string(candidate[k], 100)
    validator = KINDS.get((candidate["project"], candidate["kind"]))
    if validator is None:
        raise ValueError("unsupported project/kind")
    fields(candidate["rights"], ("basis",), ("reference",))
    if candidate["rights"]["basis"] not in ("original", "public_domain", "licensed", "synthetic"):
        raise ValueError("unsupported rights basis")
    if candidate["rights"]["basis"] in ("public_domain", "licensed"):
        https_url(candidate["rights"].get("reference"))
        https_url(candidate.get("source_url"))
    if candidate.get("source_url") is not None:
        https_url(candidate["source_url"])
    if candidate.get("supersedes_id") is not None:
        string(candidate["supersedes_id"], 64)
    if candidate["kind"] == "legal_fixture" and candidate["rights"]["basis"] != "synthetic":
        raise ValueError("synthetic rights required")
    validator(candidate["payload"])
    data = canonical(candidate)
    if len(data.encode()) > MAX_BYTES:
        raise ValueError("record too large")
    # Identity ignores source actor and origin; provenance of first submission is retained.
    identity = {k: candidate[k] for k in ("schema_version", "project", "kind", "payload", "rights")}
    identity.update(source_url=candidate.get("source_url"), supersedes_id=candidate.get("supersedes_id"))
    return hashlib.sha256(canonical(identity).encode()).hexdigest(), data

def parse_jsonl(lines):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError("duplicate JSON key")
            result[k] = v
        return result
    for line in lines:
        if not line.strip():
            continue
        if len(line.encode()) > MAX_BYTES:
            raise ValueError("line too large")
        obj = json.loads(line, object_pairs_hook=unique)
        validate(obj)
        yield obj

class Store(Protocol):
    def submit(self, candidate: dict, actor: str) -> dict: ...
    def submit_batch(self, candidates: list, actor: str) -> list: ...
    def review(self, record_id: str, approved: bool, reviewer: str) -> dict: ...
    def published(self, project: str, after: int = 0, limit: int = 20) -> list: ...

class SQLiteStore:
    """Single trusted local process; actor labels are not authentication."""
    def __init__(self, path):
        self.path = str(path)
        with closing(self.connect()) as db, db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS records (
              ingest_seq INTEGER PRIMARY KEY AUTOINCREMENT,
              id TEXT UNIQUE NOT NULL, project TEXT NOT NULL, data TEXT NOT NULL,
              status TEXT NOT NULL, submitted_by TEXT NOT NULL, created_at TEXT NOT NULL,
              reviewed_by TEXT, reviewed_at TEXT, publication_seq INTEGER UNIQUE
            );
            CREATE TABLE IF NOT EXISTS publications (
              seq INTEGER PRIMARY KEY AUTOINCREMENT, record_id TEXT UNIQUE NOT NULL
            );
            """)

    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    def row(self, db, record_id):
        row = db.execute("SELECT * FROM records WHERE id=?", (record_id,)).fetchone()
        if row is None:
            raise LookupError("record not found")
        out = dict(row)
        data = json.loads(out.pop("data"))
        return {**data, **out, "content_hash": out["id"]}

    def _submit_validated(self, db, candidate, actor, identity, data):
        existing = db.execute("SELECT id FROM records WHERE id=?", (identity,)).fetchone()
        if existing:
            return self.row(db, identity)
        previous = candidate.get("supersedes_id")
        if previous:
            prior = self.row(db, previous)
            if prior["project"] != candidate["project"] or prior["kind"] != candidate["kind"] or prior["status"] != "approved":
                raise ValueError("invalid supersedes reference")
        if candidate["kind"] == "session_summary":
            prior = self.row(db, candidate["payload"]["pack_id"])
            if prior["kind"] != "phrasal_pack" or prior["status"] != "approved" or prior["project"] != candidate["project"] or len(prior["payload"]["items"]) != candidate["payload"]["total"]:
                raise ValueError("feedback must reference an approved pack and match its size")
            known = {i["verb"].strip().casefold() for i in prior["payload"]["items"]}
            if any(v.strip().casefold() not in known for v in candidate["payload"].get("missed_verbs", [])):
                raise ValueError("missed verb not in approved pack")
        db.execute("INSERT INTO records(id,project,data,status,submitted_by,created_at) VALUES(?,?,?,'pending',?,?)",
                   (identity, candidate["project"], data, actor, stamp()))
        return self.row(db, identity)

    def submit(self, candidate, actor):
        actor = string(actor, 100)
        identity, data = validate(candidate)
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            return self._submit_validated(db, candidate, actor, identity, data)

    def submit_batch(self, candidates, actor):
        """Atomically insert at most 100 candidates, including reference checks."""
        actor = string(actor, 100)
        if not isinstance(candidates, list) or not 1 <= len(candidates) <= 100:
            raise ValueError("batch requires 1–100 candidates")
        validated = [(candidate, *validate(candidate)) for candidate in candidates]
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            return [self._submit_validated(db, candidate, actor, identity, data)
                    for candidate, identity, data in validated]

    def pending(self, project, after=0, limit=20):
        string(project, 100)
        if type(after) is not int or after < 0 or type(limit) is not int or not 1 <= limit <= 100:
            raise ValueError("invalid cursor or limit")
        with closing(self.connect()) as db:
            ids = db.execute("SELECT id FROM records WHERE project=? AND status='pending' AND ingest_seq>? ORDER BY ingest_seq LIMIT ?",
                             (project, after, limit)).fetchall()
            return [self.row(db, r["id"]) for r in ids]

    def published_record(self, record_id):
        with closing(self.connect()) as db:
            record = self.row(db, record_id)
            if record["status"] != "approved":
                raise LookupError("approved record not found")
            return record

    def on_publication(self, db, record):
        """Optional transactional hook. Never perform network I/O here."""

    def review(self, record_id, approved, reviewer):
        reviewer = string(reviewer, 100)
        if type(approved) is not bool:
            raise ValueError("boolean decision required")
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            record = self.row(db, record_id)
            if record["status"] != "pending" or record["submitted_by"].casefold() == reviewer.casefold():
                raise ValueError("separate reviewer and pending record required")
            seq = None
            if approved:
                seq = db.execute("INSERT INTO publications(record_id) VALUES(?)", (record_id,)).lastrowid
            db.execute("UPDATE records SET status=?,reviewed_by=?,reviewed_at=?,publication_seq=? WHERE id=?",
                       ("approved" if approved else "rejected", reviewer, stamp(), seq, record_id))
            result = self.row(db, record_id)
            if approved:
                self.on_publication(db, result)
            return result

    def published(self, project, after=0, limit=20):
        string(project, 100)
        if type(after) is not int or after < 0 or type(limit) is not int or not 1 <= limit <= 100:
            raise ValueError("invalid cursor or limit")
        with closing(self.connect()) as db:
            ids = db.execute("SELECT id FROM records WHERE project=? AND status='approved' AND publication_seq>? ORDER BY publication_seq LIMIT ?",
                             (project, after, limit)).fetchall()
            return [self.row(db, r["id"]) for r in ids]

def import_rows(store, rows, actor):
    """One JSON candidate per sheet cell. Validate entire batch before writing."""
    candidates = list(parse_jsonl(rows))
    return store.submit_batch(candidates, actor) if candidates else []

def export_rows(store, project, after=0, limit=20):
    """RAW values: caller supplies Google transport; no credentials or LLM calls."""
    return [[record["publication_seq"], canonical(record)] for record in store.published(project, after, limit)]
