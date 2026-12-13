import base64
import json
import sqlite3
import tempfile
import unittest

from dot_artifact_bridge.events import EVENT_NAME
from dot_artifact_bridge.pilot_mcp import PROJECT, open_store, submit
from dot_artifact_bridge.publication_pilot import ConnectedReviewStore, PublicationPilot, SubscriptionRequired

PARAMS = {"name": EVENT_NAME, "arguments": {"project": PROJECT},
          "delivery": {"mode": "webhook", "url": "https://callback.example.org/demo",
                       "secret": "whsec_" + base64.b64encode(b"x"*32).decode()}}


class Publications(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.sent = []
        self.code = 204
        self.restart()
        self.rpc("events/subscribe", PARAMS)
        pack = self.call("propose_demo_pack", challenge="BRIDGE-0123456789abcdef")
        self.pilot.store.review(pack["id"], True, "human")
        self.assertEqual(self.pilot.status()["events"], 0)
        consumer = open_store(self.tmp.name)
        self.feedback = submit(consumer, {
            "schema_version": "0.3", "project": PROJECT, "kind": "session_summary",
            "origin": "synthetic-mcp-pilot", "rights": {"basis":"synthetic"},
            "payload":{"pack_id":pack["id"],"correct":0,"total":1,"missed_verbs":["follow up"]}})["id"]
        self.assertFalse(self.pilot.tick())

    def restart(self):
        self.pilot = PublicationPilot(self.tmp.name, sender=self.send, allowed_hosts=["callback.example.org"])

    def send(self, url, body, headers, hosts):
        event = json.loads(body)
        if event.get("type") == "verification":
            return 200, json.dumps({"challenge":event["challenge"]}).encode()
        self.sent.append(event)
        return self.code, b""

    def rpc(self, method, params):
        return self.pilot.rpc({"jsonrpc":"2.0","id":1,"method":method,"params":params})

    def call(self, name, **args):
        return self.rpc("tools/call", {"name":name,"arguments":args})["result"]["structuredContent"]

    def test_review_to_delivery(self):
        self.assertEqual(self.rpc("events/list", {})["result"]["events"][0]["name"], EVENT_NAME)
        self.pilot.store.review(self.feedback, True, "human")
        self.restart()
        self.assertTrue(self.pilot.tick())
        self.assertEqual(self.sent[0]["data"], {"project":PROJECT,"record_id":self.feedback,"publication_seq":2})
        self.assertEqual(self.call("get_demo_record", record_id=self.feedback)["payload"]["correct"], 0)
        with self.assertRaises(ValueError):
            self.pilot.store.review(self.feedback, True, "human")
        self.assertFalse(self.pilot.tick())

    def test_connected_review_requires_one_live_destination(self):
        store = ConnectedReviewStore(self.pilot.path)
        with self.pilot.db() as db:
            db.execute("UPDATE subscriptions SET expires=0")
        with self.assertRaises(SubscriptionRequired):
            store.review(self.feedback, True, "human")
        self.assertEqual(self.pilot.status()["events"], 0)
        self.assertEqual(store.pending(PROJECT)[0]["id"], self.feedback)
        self.rpc("events/subscribe", PARAMS)
        other = {"url": "https://callback.example.org/other"}
        self.rpc("events/subscribe", {**PARAMS, "delivery": {**PARAMS["delivery"], **other}})
        with self.assertRaises(SubscriptionRequired):
            store.review(self.feedback, True, "human")
        self.assertEqual(self.pilot.status()["deliveries"], [])
        self.assertEqual(self.rpc("events/unsubscribe", {**PARAMS, "delivery": other})["result"], {})
        self.assertEqual(store.review(self.feedback, True, "human")["publication_seq"], 2)
        self.assertTrue(self.pilot.tick())
        self.assertEqual(len(self.sent), 1)
        self.assertEqual(self.sent[0]["data"]["record_id"], self.feedback)

    def test_rejection(self):
        self.pilot.store.review(self.feedback, False, "human")
        self.assertEqual(self.pilot.status()["events"], 0)
        self.assertFalse(self.pilot.tick())

    def test_transaction_rollback(self):
        with self.pilot.db() as db:
            db.execute("CREATE TRIGGER fail BEFORE INSERT ON outbox BEGIN SELECT RAISE(ABORT,'full'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.pilot.store.review(self.feedback, True, "human")
        self.assertEqual(self.pilot.store.pending(PROJECT)[0]["id"], self.feedback)
        self.assertEqual(len(self.pilot.store.published(PROJECT)), 1)
        self.assertEqual(self.pilot.status()["events"], 0)

    def test_filter_and_cancel(self):
        self.assertIn("error",self.rpc("events/subscribe", {**PARAMS,"arguments":{"project":"other"}}))
        self.assertIn("error",self.rpc("tools/call", {"name":"approve"}))
        self.pilot.store.review(self.feedback, True, "human")
        for _ in range(2):
            self.assertEqual(self.rpc("events/unsubscribe",PARAMS)["result"], {})
        self.assertFalse(self.pilot.tick())

    def test_retry_stable_id(self):
        self.pilot.store.review(self.feedback, True, "human")
        self.code = 503
        self.pilot.tick()
        self.restart()
        with self.pilot.db() as db:
            db.execute("UPDATE outbox SET next=0")
        self.code = 204
        self.pilot.tick()
        self.assertEqual(len(self.sent), 2)
        self.assertEqual(self.sent[0], self.sent[1])
        self.assertTrue(self.pilot.status()["deliveries"][0]["accepted"])
