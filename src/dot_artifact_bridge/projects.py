"""Single-user projects. Only the local operator interface may call review()."""
from contextlib import closing
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3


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

    def projects(self):
        with closing(self.connect()) as db:
            return [dict(id=r["id"], name=json.loads(r["config"])["name"])
                    for r in db.execute("SELECT * FROM projects ORDER BY name_key")]

    def get(self, project_id):
        with closing(self.connect()) as db:
            row = db.execute("SELECT config FROM projects WHERE id=?", (project_id,)).fetchone()
            if not row or identity(json.loads(row[0])) != project_id:
                raise ValueError("Unknown or altered project")
            return dict(id=project_id, **json.loads(row[0]))

    def propose(self, project_id, values):
        validate(self.get(project_id)["fields"], values)
        rid = identity([project_id, values])
        with closing(self.connect()) as db, db:
            db.execute("INSERT INTO proposals(id,project,body) VALUES(?,?,?) ON CONFLICT(id) DO NOTHING",
                       (rid, project_id, encode(values)))
            return dict(db.execute("SELECT id,status,publication_seq FROM proposals WHERE id=? AND project=?",
                                   (rid, project_id)).fetchone())

    def _rows(self, project_id, status, after=0):
        self.get(project_id)
        if type(after) is not int or not 0 <= after < 2**63:
            raise ValueError("Invalid cursor")
        with closing(self.connect()) as db:
            rows = db.execute("""SELECT id,body,created,publication_seq FROM proposals
                WHERE project=? AND status=? AND (publication_seq IS NULL OR publication_seq>?)
                ORDER BY publication_seq,rowid LIMIT 50""", (project_id, status, after))
            result = []
            for row in rows:
                value = dict(row)
                value["values"] = json.loads(value.pop("body"))
                if identity([project_id, value["values"]]) != value["id"]:
                    raise ValueError("Record integrity mismatch")
                result.append(value)
            return result

    def approved(self, project_id, after=0):
        return self._rows(project_id, "approved", after)

    def pending(self, project_id):
        return self._rows(project_id, "pending")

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
