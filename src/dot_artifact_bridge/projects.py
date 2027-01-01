"""Single-user projects. Only the local operator interface may call review()."""
from contextlib import closing
from datetime import date
from functools import wraps
import os
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3


def _trace(name, step, error=None):
    """Opt-in diagnostics. No arguments, IDs, payloads or exception messages."""
    folder = os.environ.get("BRIDGE_QA_DIR")
    if not folder:
        return
    entry = {"function": name, "step": step}
    if error:
        entry["error"] = type(error).__name__
    try:
        with (Path(folder) / "recorrido.log").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(entry) + "\n")
    except (OSError, ValueError):
        # A diagnostic failure must never cause a user to retry a committed decision.
        return


def paso(fn):
    @wraps(fn)
    def traced(*args, **kwargs):
        _trace(fn.__qualname__, "start")
        try:
            result = fn(*args, **kwargs)
        except Exception as exc:
            _trace(fn.__qualname__, "error", exc)
            raise
        _trace(fn.__qualname__, "ok")
        return result
    return traced


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def identity(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


def label(value, size=120):
    if (not isinstance(value, str) or not value.strip() or len(value) > size
            or not value.isprintable()):
        raise ValueError("Expected short printable text")
    return value.strip()


def validate(fields, values):
    if not isinstance(values, dict) or values.keys() != fields.keys():
        raise ValueError("Use exactly the configured fields")
    for key, kind in fields.items():
        value = values[key]
        if kind == "text":
            label(value, 2000)
        elif kind == "number":
            if type(value) not in (int, float) or abs(value) > 2**53-1 or not math.isfinite(value):
                raise ValueError("Invalid number")
        elif kind == "boolean":
            if type(value) is not bool:
                raise ValueError("Expected boolean")
        elif kind == "date":
            if date.fromisoformat(label(value, 10)).isoformat() != value:
                raise ValueError("Expected YYYY-MM-DD")
        else:
            raise ValueError("Unknown field type")
    if len(encode(values).encode()) > 16000:
        raise ValueError("Record too large")


class Projects:
    def __init__(self, directory):
        self.path = Path(directory) / "projects.sqlite3"
        if any(p.is_symlink() or p.is_junction() for p in self.path.parent.glob("projects.sqlite3*")):
            raise PermissionError("Linked database files are unsupported")
        with closing(self.connect()) as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS projects (
                    id TEXT PRIMARY KEY, name_key TEXT UNIQUE NOT NULL, config TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS proposals (
                    id TEXT PRIMARY KEY, project TEXT NOT NULL REFERENCES projects(id),
                    body TEXT NOT NULL, status TEXT DEFAULT 'pending' NOT NULL
                    CHECK(status IN ('pending','approved','rejected')),
                    created TEXT DEFAULT CURRENT_TIMESTAMP, reviewed TEXT,
                    publication_seq INTEGER, UNIQUE(project,publication_seq));
            """)

    def connect(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        return db

    @paso
    def create(self, name, goal, fields, destination, cadence="manual"):
        if not isinstance(fields, dict) or not 1 <= len(fields) <= 24:
            raise ValueError("Choose 1–24 fields")
        for key, kind in fields.items():
            if not re.fullmatch("[a-z][a-z0-9_]{0,47}", key) or kind not in ("text","number","date","boolean"):
                raise ValueError("Use lowercase field identifiers and text, number, date or boolean")
        config = dict(name=label(name), goal=label(goal, 500), fields=fields,
                      destination=label(destination, 300), cadence=label(cadence))
        key = config["name"].casefold()
        pid = identity(config)
        with closing(self.connect()) as db, db:
            db.execute("INSERT INTO projects VALUES(?,?,?) ON CONFLICT(name_key) DO NOTHING",
                       (pid, key, encode(config)))
            if db.execute("SELECT id FROM projects WHERE name_key=?", (key,)).fetchone()[0] != pid:
                raise ValueError("Project name in use. Existing settings preserved.")
        return dict(id=pid, **config)

    @paso
    def projects(self):
        with closing(self.connect()) as db:
            return [dict(id=r["id"], name=json.loads(r["config"])["name"])
                    for r in db.execute("SELECT * FROM projects ORDER BY name_key")]

    @paso
    def get(self, project_id):
        with closing(self.connect()) as db:
            row = db.execute("SELECT config FROM projects WHERE id=?", (project_id,)).fetchone()
            if not row or identity(json.loads(row[0])) != project_id:
                raise ValueError("Unknown or altered project")
            return dict(id=project_id, **json.loads(row[0]))

    @paso
    def propose(self, project_id, values):
        validate(self.get(project_id)["fields"], values)
        rid = identity([project_id, values])
        with closing(self.connect()) as db, db:
            db.execute("INSERT INTO proposals(id,project,body) VALUES(?,?,?) ON CONFLICT(id) DO NOTHING",
                       (rid, project_id, encode(values)))
            return dict(db.execute("SELECT id,status,publication_seq FROM proposals WHERE id=? AND project=?",
                                   (rid, project_id)).fetchone())

    @paso
    def _checked_record(self, project_id, row):
        values = json.loads(row["body"])
        status, seq = row["status"], row["publication_seq"]
        if (identity([project_id, values]) != row["id"]
                or (status == "pending") != (row["reviewed"] is None)
                or (status == "approved") != (seq is not None)
                or (seq is not None and (type(seq) is not int or seq < 1))):
            raise ValueError("Record integrity mismatch")
        return values

    @paso
    def record_status(self, project_id, record_id):
        """Read a single local receipt. Never return proposal values or infer delivery."""
        self.get(project_id)
        with closing(self.connect()) as db:
            row = db.execute(
                "SELECT id,body,status,created,reviewed,publication_seq FROM proposals "
                "WHERE project=? AND id=?", (project_id, record_id)).fetchone()
        if row is None:
            raise ValueError("Unknown proposal")
        self._checked_record(project_id, row)
        return {key: row[key] for key in ("id", "status", "created", "reviewed", "publication_seq")}

    @paso
    def counts(self, project_id):
        """Count the entire project, independent of the pending and publication page sizes."""
        self.get(project_id)
        totals = dict(pending=0, approved=0, rejected=0)
        with closing(self.connect()) as db:
            totals.update(db.execute(
                "SELECT status,COUNT(*) FROM proposals WHERE project=? GROUP BY status",
                (project_id,)).fetchall())
        return totals

    @paso
    def decisions(self, project_id):
        """Local review UI only. The MCP publication feed stays approved-only."""
        self.get(project_id)
        with closing(self.connect()) as db:
            rows = db.execute(
                "SELECT id,body,status,created,reviewed,publication_seq FROM proposals "
                "WHERE project=? AND status IN ('approved','rejected') "
                "ORDER BY reviewed DESC, rowid DESC", (project_id,)).fetchall()
        results = []
        for row in rows:
            record = dict(row)
            record["values"] = self._checked_record(project_id, row)
            del record["body"]
            results.append(record)
        return results

    @paso
    def _rows(self, project_id, status, after=0):
        self.get(project_id)
        if type(after) is not int or not 0 <= after < 2**63:
            raise ValueError("Invalid cursor")
        with closing(self.connect()) as db:
            rows = db.execute("""SELECT id,body,status,created,reviewed,publication_seq FROM proposals
                WHERE project=? AND status=? AND (publication_seq IS NULL OR publication_seq>?)
                ORDER BY publication_seq,rowid LIMIT 50""", (project_id, status, after))
            result = []
            for row in rows:
                value = {key: row[key] for key in ("id", "created", "publication_seq")}
                value["values"] = self._checked_record(project_id, row)
                result.append(value)
            return result

    @paso
    def approved(self, project_id, after=0):
        return self._rows(project_id, "approved", after)

    @paso
    def pending(self, project_id):
        return self._rows(project_id, "pending")

    @paso
    def review(self, project_id, record_id, decision):
        if decision not in ("approve", "reject"):
            raise ValueError("Choose approve or reject")
        self.get(project_id)
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT body FROM proposals WHERE project=? AND id=? AND status='pending'",
                             (project_id, record_id)).fetchone()
            if not row or identity([project_id, json.loads(row[0])]) != record_id:
                raise ValueError("Pending record unavailable or changed")
            seq = None
            if decision == "approve":
                seq = db.execute("SELECT COALESCE(MAX(publication_seq),0)+1 FROM proposals WHERE project=?",
                                 (project_id,)).fetchone()[0]
            status = "approved" if seq else "rejected"
            db.execute("UPDATE proposals SET status=?,reviewed=CURRENT_TIMESTAMP,publication_seq=? WHERE id=?",
                       (status, seq, record_id))
            return dict(id=record_id, status=status, publication_seq=seq)
