import base64
from contextlib import closing
import json
import sqlite3
import tempfile
import unittest

from dot_artifact_bridge.project_relay import ProjectRelay, inventory, MAX_ATTEMPTS
from dot_artifact_bridge.projects import Projects

KEY = "whsec_" + base64.b64encode(b"t" * 32).decode()


class RelayTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = Projects(folder.name)
        self.review = Projects(folder.name)
        self.now = 1000
        self.sent = []
        self.a, self.b = [
            self.store.create(name, "Private goal", {"item": "text"}, "Private destination")["id"]
            for name in ("Alpha", "Beta")]
        self.relay = self.open()
        self.relay.enable()

    def open(self, project=None, sub="sub_a"):
        return ProjectRelay(self.store, project or self.a, sub, clock=lambda: self.now)

    def publish(self, value="Private value", project=None):
        project = project or self.a
        rid = self.store.propose(project, {"item": value})["id"]
        return self.review.review(project, rid, "approve")["id"]

    def send(self, body, headers):
        self.sent.append((body, headers))
        return 204

    def test_inventory_is_independent(self):
        result = inventory(desktop=["list_approved"], artifact=[])
        self.assertEqual(result["dot"]["list_approved"], "unknown")
        self.assertEqual(result["artifact"]["list_approved"], "absent")
        self.assertEqual(result["desktop"]["list_approved"], "available")
        with self.assertRaises(ValueError):
            inventory(dot="list_approved")

    def test_opt_in_and_rejection(self):
        self.publish(project=self.b)
        other = self.open(self.b, "sub_b")
        other.enable()
        rid = self.store.propose(self.a, {"item": "Test"})["id"]
        self.assertEqual(self.relay.deliver_one(KEY, self.send), "idle")
        self.review.review(self.a, rid, "reject")
        for relay in (self.relay, other):
            self.assertEqual(relay.deliver_one(KEY, self.send), "idle")
        self.assertFalse(self.sent)

    def test_restart_signing_and_scope(self):
        rid = self.publish()
        self.publish(project=self.b)
        relay = self.open()
        relay.enable()
        self.assertEqual(relay.deliver_one(KEY, self.send), "accepted")
        self.assertEqual(self.relay.deliver_one(KEY, self.send), "idle")
        [(body, headers)] = self.sent
        event = json.loads(body)
        self.assertEqual(event["data"], {"project": self.a, "record_id": rid, "publication_seq": 1})
        self.assertNotIn(b"Private", body)
        self.assertEqual(event["eventId"], headers["webhook-id"])
        self.assertTrue(headers["webhook-signature"].startswith("v1,"))
        self.assertEqual(headers["X-MCP-Subscription-Id"], "sub_a")

    def test_atomic_on_outbox_failure(self):
        with closing(self.store.connect()) as db, db:
            db.execute("""CREATE TRIGGER fail BEFORE INSERT ON project_outbox
                          BEGIN SELECT RAISE(ABORT,'disk failure'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.publish()
        self.assertEqual(len(self.store.pending(self.a)), 1)
        self.assertFalse(self.store.approved(self.a))

    def test_timeout_retry_fifo(self):
        self.publish()
        self.publish("Second")
        def timeout(body, headers):
            self.send(body, headers)
            self.assertEqual(self.open().deliver_one(KEY, self.send), "waiting")
            raise TimeoutError()
        self.assertEqual(self.relay.deliver_one(KEY, timeout), "retry")
        self.now += 1
        for _ in range(2):
            self.assertEqual(self.open().deliver_one(KEY, self.send), "accepted")
        self.assertEqual(self.sent[0][0], self.sent[1][0])
        self.assertEqual([json.loads(b)["data"]["publication_seq"] for b, _ in self.sent], [1, 1, 2])

    def test_finite_retries(self):
        self.publish()
        for _ in range(MAX_ATTEMPTS):
            self.relay.deliver_one(KEY, lambda *_: 302)
            self.now += 100
        self.assertEqual(self.relay.deliver_one(KEY, self.send), "blocked")
        self.assertFalse(self.sent)

    def test_disconnect_and_rebind(self):
        with self.assertRaises(ValueError):
            self.open(self.b).enable()
        other = self.open(self.b, "sub_b")
        other.enable()
        self.publish(project=self.b)
        self.publish()
        self.relay.disconnect()
        self.publish("While offline")
        replacement = self.open(self.a, "sub_new")
        replacement.enable()
        self.relay.disconnect()
        self.assertEqual(self.relay.deliver_one(KEY, self.send), "disconnected")
        self.assertEqual(replacement.deliver_one(KEY, self.send), "idle")
        self.assertEqual(other.deliver_one(KEY, self.send), "accepted")
        self.assertEqual(len(self.store.approved(self.a)), 2)

    def test_late_response_cannot_overwrite_new_lease(self):
        self.publish()
        def late(*_):
            self.now += 100
            self.assertEqual(self.open().deliver_one(KEY, self.send), "accepted")
            return 500
        self.assertEqual(self.relay.deliver_one(KEY, late), "stale")
        self.assertEqual(self.relay.deliver_one(KEY, self.send), "idle")
