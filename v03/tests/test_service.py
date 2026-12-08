import os
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import json
from fastapi.testclient import TestClient
from service import app, propose, published_metadata

class ServiceTest(unittest.TestCase):
    def test_rest_mcp_same_store(self):
        fixture = json.loads((Path(__file__).parents[1]/"examples/english-phrasal-pack.json").read_text())
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {"BRIDGE_V03_DB": d+"/test.db"}), TestClient(app) as client:
            item = propose(fixture)
            self.assertEqual(item["status"],"pending")
            self.assertEqual(client.get("/v3/published",params={"project":"english-journey"}).json(),[])
            duplicate = client.post("/v3/candidates",json=fixture).json()
            self.assertEqual(duplicate["id"],item["id"])
            self.assertEqual(client.post("/v3/review/"+item["id"],params={"approved":"true"}).status_code,200)
            self.assertEqual(published_metadata("english-journey")[0]["id"],item["id"])
            self.assertEqual(client.get("/v3/published",params={"project":"english-journey"}).json()[0]["id"],item["id"])
            self.assertEqual(client.post("/v3/review/"+item["id"],params={"approved":"true"}).status_code,422)
