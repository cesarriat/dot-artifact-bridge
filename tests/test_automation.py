import tempfile
import unittest
from pathlib import Path
from dot_artifact_bridge.protocol import SQLiteStore
from dot_artifact_bridge.automation import run_policy

def pack(n, count=10):
    return {"schema_version":"0.3","project":"english-journey","kind":"phrasal_pack","origin":"dot","rights":{"basis":"original"},"payload":{"title":f"Test {n}","items":[{"verb":f"{v} up","answer":f"{v} up","meaning_es":"prueba","exercise":f"Test {n} item {v} ___ .","example":f"Test {n} example {v}."} for v in ["check","look","pick","bring","give","take","set","hold","make","turn"][:count]]}}
class AutomationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.store=SQLiteStore(Path(self.temp.name)/"test.sqlite")
    def test_dry_run_and_idempotent_apply(self):
        r=self.store.submit(pack(1),"producer")
        self.assertEqual(run_policy(self.store)["results"][0]["decision"],"eligible")
        self.assertEqual(self.store.published("english-journey"),[])
        self.assertEqual(run_policy(self.store,apply=True)["results"][0]["decision"],"approved")
        self.assertEqual(self.store.published_record(r["id"])["reviewed_by"],"policy:english-low-risk-v1")
        self.assertEqual(run_policy(self.store,apply=True)["scanned"],0)
    def test_exception_and_pagination(self):
        self.store.submit(pack(1,2),"producer")
        self.store.submit(pack(2),"producer")
        a=run_policy(self.store,apply=True,limit=1)
        self.assertEqual(a["results"][0]["decision"],"exception")
        b=run_policy(self.store,apply=True,after=a["next_cursor"],limit=1)
        self.assertEqual(b["results"][0]["decision"],"approved")
        self.assertEqual(len(self.store.pending("english-journey")),1)
    def test_legal_excluded(self):
        self.store.submit({"schema_version":"0.3","project":"arandu","kind":"legal_fixture","origin":"dot","rights":{"basis":"synthetic"},"payload":{"title":"Test","document_ref":"Test","evidence":"Test","synthetic":True}},"producer")
        self.assertEqual(run_policy(self.store,apply=True)["scanned"],0)
        self.assertEqual(len(self.store.pending("arandu")),1)
    def test_feedback(self):
        r=self.store.submit(pack(1),"producer")
        run_policy(self.store,apply=True)
        feedback={"schema_version":"0.3","project":"english-journey","kind":"session_summary","origin":"artifact","rights":{"basis":"original"},"payload":{"pack_id":r["id"],"correct":8,"total":10,"missed_verbs":["check up","look up"]}}
        self.store.submit(feedback,"consumer")
        self.assertEqual(run_policy(self.store,apply=True)["results"][0]["decision"],"approved")
    def test_no_self_approval(self):
        self.store.submit(pack(1),"policy:english-low-risk-v1")
        self.assertEqual(run_policy(self.store,apply=True)["results"][0]["decision"],"exception")

    def test_read_only_dashboard(self):
        from dot_artifact_bridge.dashboard import render_dashboard
        self.store.submit(pack(1,2),"producer")
        page=render_dashboard(self.store)
        self.assertIn("expected ten exercises",page)
        self.assertIn("Local prototype",page)
        self.assertEqual(len(self.store.pending("english-journey")),1)
