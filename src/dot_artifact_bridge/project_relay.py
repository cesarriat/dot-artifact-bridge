"""Opt-in Projects outbox. Only a trusted local operator may bind a subscription.

No listener, network client or credentials on disk. A future adapter must verify
the subscription, project access and destination before supplying a sender.
"""
from contextlib import closing
import re
import secrets
import time

from .events import ID_PATTERN, signed_webhook
from .projects import identity

EVENT = "bridge.project.published"
MAX_ATTEMPTS = 5
LEASE_SECONDS = 60

# Plain SQL so the existing review app needs no process-local SQLite functions.
SCHEMA = """
CREATE TABLE IF NOT EXISTS project_bindings (
    project TEXT PRIMARY KEY REFERENCES projects(id),
    subscription TEXT UNIQUE NOT NULL
);
CREATE TABLE IF NOT EXISTS project_outbox (
    project TEXT NOT NULL REFERENCES project_bindings(project) ON DELETE CASCADE,
    seq INTEGER NOT NULL CHECK(seq > 0),
    record_id TEXT NOT NULL UNIQUE REFERENCES proposals(id),
    occurred TEXT NOT NULL,
    attempts INTEGER NOT NULL DEFAULT 0,
    due INTEGER NOT NULL DEFAULT 0,
    lease TEXT,
    accepted INTEGER,
    PRIMARY KEY(project, seq)
);
CREATE TRIGGER IF NOT EXISTS enqueue_project_publication
AFTER UPDATE OF status ON proposals
WHEN OLD.status='pending' AND NEW.status='approved'
 AND EXISTS (SELECT 1 FROM project_bindings WHERE project=NEW.project)
BEGIN
    INSERT INTO project_outbox(project, seq, record_id, occurred)
    VALUES (NEW.project, NEW.publication_seq, NEW.id, NEW.reviewed);
END;
"""


def inventory(*, dot=None, artifact=None, desktop=None):
    """Compare complete, caller-supplied tool lists. None means unobserved."""
    result = {}
    for client, tools in (("dot", dot), ("artifact", artifact), ("desktop", desktop)):
        if tools is not None:
            if not isinstance(tools, (set, list, tuple)) or not all(isinstance(t, str) for t in tools):
                raise ValueError("Expected tool names from a single client")
            tools = set(tools)
        result[client] = {
            name: "unknown" if tools is None else "available" if name in tools else "absent"
            for name in ("get_project", "list_approved", "propose_record")
        }
    return result


def _event(row):
    project, rid, seq = row["project"], row["record_id"], row["seq"]
    if not re.fullmatch(ID_PATTERN, rid) or type(seq) is not int or seq < 1:
        raise ValueError("Invalid publication metadata")
    return {"eventId": "evt_" + identity([EVENT, project, rid, seq]),
            "name": EVENT, "timestamp": row["occurred"].replace(" ", "T") + "Z",
            "data": {"project": project, "record_id": rid, "publication_seq": seq},
            "cursor": None}


class ProjectRelay:
    def __init__(self, store, project, subscription, *, clock=time.time):
        store.get(project)
        if not isinstance(subscription, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", subscription):
            raise ValueError("Invalid subscription")
        self.store, self.project, self.subscription = store, project, subscription
        self.clock = clock

    def enable(self):
        """Start at the next approval. Never replace another binding silently."""
        with closing(self.store.connect()) as db, db:
            db.executescript(SCHEMA)
            db.execute("BEGIN IMMEDIATE")
            db.execute("INSERT OR IGNORE INTO project_bindings VALUES (?,?)",
                       (self.project, self.subscription))
            if not self._bound(db):
                raise ValueError("Project or subscription already bound")

    def _bound(self, db):
        return db.execute("SELECT 1 FROM project_bindings WHERE project=? AND subscription=?",
                          (self.project, self.subscription)).fetchone() is not None

    def disconnect(self):
        """Drop this binding and its delivery state. In-flight IO cannot be recalled."""
        with closing(self.store.connect()) as db, db:
            db.execute("DELETE FROM project_bindings WHERE project=? AND subscription=?",
                       (self.project, self.subscription))

    def deliver_one(self, secret, send):
        """Send at most one FIFO item. send(body, headers) must time out before the lease.

        An ambiguous failure may deliver twice. Receivers deduplicate by eventId.
        Accepted means HTTP acceptance only, never that a client applied the data.
        """
        with closing(self.store.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if not self._bound(db):
                return "disconnected"
            row = db.execute("""SELECT * FROM project_outbox WHERE project=?
                                AND accepted IS NULL ORDER BY seq LIMIT 1""",
                             (self.project,)).fetchone()
            if not row:
                return "idle"
            now = int(self.clock())
            if row["due"] > now:
                return "waiting"
            if row["attempts"] >= MAX_ATTEMPTS:
                return "blocked"
            event = _event(row)
            body, headers = signed_webhook(event, self.subscription, secret, now)
            lease = secrets.token_hex(16)
            db.execute("""UPDATE project_outbox SET attempts=attempts+1, lease=?, due=?
                          WHERE project=? AND seq=?""",
                       (lease, now + LEASE_SECONDS, self.project, row["seq"]))

        try:
            status = send(body, headers)
        except OSError:
            status = None
        ok = type(status) is int and 200 <= status < 300
        now = int(self.clock())
        with closing(self.store.connect()) as db, db:
            changed = db.execute("""UPDATE project_outbox SET accepted=?, lease=NULL, due=?
                                    WHERE project=? AND seq=? AND lease=?""",
                                 (now if ok else None, now + 2 ** row["attempts"],
                                  self.project, row["seq"], lease)).rowcount
        if not changed:
            return "stale"
        if ok:
            return "accepted"
        return "blocked" if row["attempts"] + 1 >= MAX_ATTEMPTS else "retry"
