import base64
import hashlib
import hmac
import json
import unittest
from dot_artifact_bridge.events import event_definition, feedback_event, signed_webhook


class EventsTests(unittest.TestCase):
    def setUp(self):
        self.record = {"kind": "session_summary", "status": "approved",
                       "project": "english-journey", "id": "a" * 64,
                       "publication_seq": 2, "reviewed_at": "2026-12-09T00:00:00+00:00",
                       "payload": {"private": "must not leave"}}

    def test_catalog_and_minimal_payload(self):
        event = feedback_event(self.record)
        definition = event_definition()
        self.assertEqual(event["name"], definition["name"])
        self.assertEqual(set(event["data"]), set(definition["payloadSchema"]["required"]))
        self.assertNotIn("private", json.dumps(event))
        self.assertIsNone(event["cursor"])

    def test_stable_id_and_distinct_publication(self):
        event = feedback_event(self.record)
        self.assertEqual(event, feedback_event(self.record))
        self.assertNotEqual(event["eventId"], feedback_event(dict(self.record, publication_seq=3))["eventId"])

    def test_only_approved_feedback(self):
        for kwargs in ({"status": "pending"}, {"kind": "phrasal_pack"}, {"publication_seq": True},
                       {"project": "other/project"}, {"reviewed_at": "2026-12-09T00:00:00"}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                feedback_event(dict(self.record, **kwargs))

    def test_wire_signature(self):
        key = b"x" * 32
        event = feedback_event(self.record)
        body, headers = signed_webhook(event, "sub_test", "whsec_" + base64.b64encode(key).decode(), 1796774400)
        expected = hmac.new(key, b".".join([headers["webhook-id"].encode(), b"1796774400", body]), hashlib.sha256).digest()
        self.assertEqual(headers["webhook-signature"], "v1," + base64.b64encode(expected).decode())
        self.assertEqual(json.loads(body), event)
        self.assertNotEqual(expected, hmac.new(key, b".".join([headers["webhook-id"].encode(), b"1796774400", body + b" "]), hashlib.sha256).digest())

    def test_bad_secret(self):
        with self.assertRaises(ValueError):
            signed_webhook(feedback_event(self.record), "sub_test", "not-secret", 1)


if __name__ == "__main__":
    unittest.main()
