"""Offline tests, including an actual HTTP MCP endpoint with injected callback transport."""
import base64
import hashlib
import hmac
import json
import tempfile
import time
import unittest
from pathlib import Path

from dot_artifact_bridge.event_pilot import NAME, Pilot, callback_parts, public_addresses, create_app

SECRET = "whsec_" + base64.b64encode(b"x" * 32).decode()
URL = "https://callback.example.com/test"
PARAMS = {"name": NAME, "arguments": {}, "delivery": {"mode": "webhook", "url": URL, "secret": SECRET}, "cursor": None}
CHALLENGE = "BRIDGE-EVENT-12345678"


class EventTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.calls = []
        self.status = 200
        self.bad_challenge = False
        self.pilot = Pilot(Path(self.tmp.name), self.sender, ["callback.example.com"])

    def sender(self, url, body, headers, hosts):
        assert url == URL and "callback.example.com" in hosts
        verified = hmac.digest(b"x"*32, f"{headers['webhook-id']}.{headers['webhook-timestamp']}.".encode()+body, "sha256")
        assert headers["webhook-signature"] == "v1," + base64.b64encode(verified).decode()
        event = json.loads(body)
        self.calls.append((event, headers))
        if event.get("type") == "verification":
            return 200, json.dumps({"challenge": "incorrect" if self.bad_challenge else event["challenge"]}).encode()
        return self.status, b""

    def rpc(self, method, params=None):
        return self.pilot.rpc({"jsonrpc":"2.0","id":1,"method":method,"params":params or {}})

    def test_discovery(self):
        self.assertEqual(self.rpc("initialize",{"protocolVersion":"2025-11-25"})["result"]["capabilities"]["events"], {})
        self.assertEqual(self.rpc("events/list")["result"]["events"][0]["name"], NAME)
        self.assertEqual([t["name"] for t in self.rpc("tools/list")["result"]["tools"]], ["server_info"])
        self.assertEqual(self.rpc("tools/call",{"name":"emit"})["error"]["code"], -32601)

    def test_verification_failure(self):
        self.bad_challenge = True
        self.assertEqual(self.rpc("events/subscribe",PARAMS)["error"]["code"], -32015)
        self.assertEqual(self.pilot.status()["active_subscriptions"],0)

    def test_subscribe_publish_retry_and_persistence(self):
        a=self.rpc("events/subscribe",PARAMS)["result"]
        b=self.rpc("events/subscribe",PARAMS)["result"]
        self.assertEqual(a["id"],b["id"])
        self.assertEqual(self.pilot.status()["active_subscriptions"],1)
        ev=self.pilot.emit(CHALLENGE)
        self.assertEqual(ev,self.pilot.emit(CHALLENGE))
        self.status=503
        self.assertTrue(self.pilot.tick())
        self.assertFalse(self.pilot.status()["deliveries"][0]["accepted"])
        self.assertFalse(self.pilot.tick())
        with self.pilot.db() as db:
            db.execute("UPDATE outbox SET next=0")
        self.status=204
        self.pilot=Pilot(self.tmp.name,self.sender,["callback.example.com"])
        self.assertTrue(self.pilot.tick())
        self.assertTrue(self.pilot.status()["deliveries"][0]["accepted"])
        events=[(e,h) for e,h in self.calls if "eventId" in e]
        self.assertEqual(len(events),2)
        self.assertEqual(events[0][0],events[1][0])
        self.assertEqual(events[0][1]["webhook-id"],events[1][1]["webhook-id"])
        self.assertEqual(events[0][0]["data"],{"challenge":CHALLENGE})

    def test_url_only_cancellation(self):
        self.rpc("events/subscribe", PARAMS)
        short = {**PARAMS, "delivery": {"url": URL}}
        self.assertIn("error", self.rpc("events/subscribe", short))
        for mode in ("other", None):
            invalid = {**short, "delivery": {"url": URL, "mode": mode}}
            self.assertIn("error", self.rpc("events/unsubscribe", invalid))
        self.assertEqual(self.pilot.status()["active_subscriptions"], 1)
        for _ in range(2):
            self.assertEqual(self.rpc("events/unsubscribe", short)["result"], {})
        self.assertEqual(self.pilot.status()["active_subscriptions"], 0)

    def test_unsubscribe_and_expiry(self):
        self.rpc("events/subscribe",PARAMS)
        self.pilot.emit(CHALLENGE)
        self.assertEqual(self.rpc("events/unsubscribe",PARAMS)["result"],{})
        self.assertEqual(self.rpc("events/unsubscribe",PARAMS)["result"],{})
        self.assertFalse(self.pilot.tick())
        self.rpc("events/subscribe",PARAMS)
        self.pilot.emit("BRIDGE-EVENT-87654321")
        with self.pilot.db() as db:
            db.execute("UPDATE subscriptions SET expires=0")
        self.assertFalse(self.pilot.tick())

    def test_callback_limits(self):
        for url in ("http://callback.example.com","https://foo:bar@callback.example.com","https://callback.example.com:444","https://callback.example.com/#x"):
            with self.assertRaises(ValueError):
                callback_parts(url)
        with self.assertRaises(ValueError):
            public_addresses("callback.example.com",lambda *a,**k:[(0,0,0,"",("127.0.0.1",443))])
        with self.assertRaises(ValueError):
            public_addresses("callback.example.com",lambda *a,**k:[(0,0,0,"",("8.8.8.8",443)),(0,0,0,"",("10.0.0.1",443))])
        self.assertEqual(public_addresses("callback.example.com",lambda *a,**k:[(0,0,0,"",("8.8.8.8",443))]),["8.8.8.8"])
        p={**PARAMS,"delivery":{**PARAMS["delivery"],"url":"https://wrong.example.com"}}
        self.assertEqual(self.rpc("events/subscribe",p)["error"]["code"], -32015)
        self.assertEqual(len(self.calls),0)

    def test_http(self):
        from starlette.testclient import TestClient
        with TestClient(create_app(self.pilot,8766),base_url="http://127.0.0.1:8766") as c:
            request={"jsonrpc":"2.0","id":1,"method":"events/list"}
            self.assertEqual(c.post("/mcp",json=request).json()["result"]["events"][0]["name"],NAME)
            self.assertEqual(c.post("/mcp",json=request,headers={"origin":"https://untrusted.example"}).status_code,403)
            self.assertEqual(c.get("/mcp").status_code,405)
            self.assertEqual(c.post("/mcp",json={"jsonrpc":"2.0","method":"notifications/initialized"}).status_code,202)


if __name__ == "__main__":
    unittest.main()
