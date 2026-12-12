import os
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import json
from fastapi.testclient import TestClient
from dot_artifact_bridge.service import create_app, propose, published_metadata

class ServiceTest(unittest.TestCase):
    def test_rest_mcp_same_store(self):
        fixture = json.loads((Path(__file__).parents[1]/"examples/english-phrasal-pack.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {"BRIDGE_V03_DB": d+"/test.db"}), TestClient(create_app()) as client:
            item = propose(fixture)
            self.assertEqual(item["status"],"pending")
            self.assertEqual(client.get("/v3/published",params={"project":"english-journey"}).json(),[])
            duplicate = client.post("/v3/candidates",json=fixture).json()
            self.assertEqual(duplicate["id"],item["id"])
            self.assertEqual(client.post("/v3/review/"+item["id"],params={"approved":"true"}).status_code,200)
            self.assertEqual(published_metadata("english-journey")[0]["id"],item["id"])
            self.assertEqual(client.get("/v3/published",params={"project":"english-journey"}).json()[0]["id"],item["id"])
            self.assertEqual(client.post("/v3/review/"+item["id"],params={"approved":"true"}).status_code,422)

    def test_batch_and_lookup(self):
        fixture = json.loads((Path(__file__).parents[1]/"examples/english-phrasal-pack.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {"BRIDGE_V03_DB": d+"/test.db"}), TestClient(create_app()) as client:
            self.assertEqual(client.get("/health").json()["version"], "0.8.0a1")
            self.assertEqual(client.post("/v3/candidates/batch", json=[fixture, {}]).status_code, 422)
            self.assertEqual(client.get("/v3/pending", params={"project":"english-journey"}).json(), [])
            items = client.post("/v3/candidates/batch", json=[fixture,fixture]).json()
            record_id = items[0]["id"]
            self.assertEqual(items[1]["id"], record_id)
            self.assertEqual(client.get("/v3/published/"+record_id).status_code, 422)
            self.assertEqual(client.post("/v3/review/"+record_id, params={"approved":"true"}).status_code, 200)
            self.assertEqual(client.get("/v3/published/"+record_id).json()["status"], "approved")
