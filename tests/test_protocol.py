import copy
import json
import tempfile
import unittest
from pathlib import Path
from dot_artifact_bridge.protocol import SQLiteStore, canonical, import_rows, export_rows, validate

FIXTURE = json.loads((Path(__file__).parents[1]/"examples/english-phrasal-pack.json").read_text(encoding="utf-8"))
class ContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = SQLiteStore(Path(self.tmp.name)/"test.db")
        self.candidate = copy.deepcopy(FIXTURE)
    def submit(self):
        return self.store.submit(self.candidate, "dot")
    def test_review_gate(self):
        item = self.submit()
        self.assertEqual(self.store.published("english-journey"), [])
        with self.assertRaises(ValueError): self.store.review(item["id"], True, "DOT")
        first = self.store.review(item["id"], True, "human")
        self.assertEqual(first["publication_seq"], 1)
        self.assertEqual(self.store.published("english-journey"), [first])
        self.assertEqual(self.store.published("arandu"), [])
        with self.assertRaises(ValueError): self.store.review(item["id"], True, "human")
    def test_dedupe(self):
        one = self.submit()
        self.candidate["origin"] = "other"
        self.assertEqual(self.store.submit(self.candidate, "other"), one)
    def test_out_of_order(self):
        a = self.submit()
        self.candidate["payload"]["title"] = "different"
        b = self.submit()
        b = self.store.review(b["id"], True, "human")
        a = self.store.review(a["id"], True, "human")
        self.assertEqual(self.store.published("english-journey", b["publication_seq"]), [a])
        self.assertGreater(a["publication_seq"], b["publication_seq"])
    def test_rejection(self):
        a = self.submit()
        self.store.review(a["id"], False, "human")
        self.assertEqual(self.store.published("english-journey"), [])
    def test_invalid(self):
        for key, value in [("schema_version","9"), ("project","unknown"), ("status","approved"), ("source_url","http://example.org")]:
            item = dict(self.candidate, **{key:value})
            with self.assertRaises(ValueError): validate(item)
    def test_rights(self):
        self.candidate["rights"] = {"basis":"licensed"}
        with self.assertRaises(ValueError): self.submit()
    def test_feedback(self):
        a = self.submit()
        feedback = dict(schema_version="0.3", project="english-journey",kind="session_summary",origin="artifact",rights={"basis":"synthetic"},payload={"pack_id":a["id"],"correct":8,"total":10})
        with self.assertRaises(ValueError): self.store.submit(feedback,"artifact")
        self.store.review(a["id"],True,"human")
        b = self.store.submit(feedback,"artifact")
        self.assertEqual(b["status"],"pending")
        self.store.review(b["id"],True,"human")
        self.assertEqual(len(self.store.published("english-journey")),2)
    def test_adaptive_summary(self):
        a = self.submit()
        self.store.review(a["id"], True, "human")
        feedback = dict(schema_version="0.3", project="english-journey", kind="session_summary", origin="artifact", rights={"basis":"original"}, payload={"pack_id":a["id"],"correct":8,"total":10,"missed_verbs":["put off","wrap up"]})
        bad = copy.deepcopy(feedback)
        bad["payload"]["missed_verbs"] = ["unknown","wrap up"]
        with self.assertRaises(ValueError): self.store.submit(bad,"artifact")
        bad["payload"]["missed_verbs"] = ["put off"]
        with self.assertRaises(ValueError): self.store.submit(bad,"artifact")
        b = self.store.submit(feedback,"artifact")
        self.assertEqual(self.store.published("english-journey"),[self.store.published_record(a["id"])])
        self.store.review(b["id"], True, "human")
        self.assertEqual(self.store.published_record(b["id"])["payload"]["missed_verbs"],["put off","wrap up"])
    def test_hash_vectors(self):
        path = Path(__file__).parents[1]/"kit/vectors.json"
        for vector in json.loads(path.read_text(encoding="utf-8")):
            self.assertEqual(validate(vector["candidate"])[0],vector["sha256"],vector["name"])
    def test_transport(self):
        line = canonical(self.candidate)
        a, = import_rows(self.store,[line],"dot")
        self.store.review(a["id"], True, "human")
        seq, out = export_rows(self.store,"english-journey")[0]
        self.assertEqual(seq, 1)
        self.assertEqual(json.loads(out)["id"],a["id"])
    def test_invalid_batch(self):
        with self.assertRaises(ValueError): import_rows(self.store,[canonical(self.candidate),'{"a":1,"a":2}'],"dot")
        self.assertEqual(self.submit()["ingest_seq"],1)
    def test_atomic_reference_rollback(self):
        other = copy.deepcopy(self.candidate)
        other["payload"]["title"] = "new pack"
        other["supersedes_id"] = "missing"
        with self.assertRaises(LookupError):
            self.store.submit_batch([self.candidate, other], "dot")
        self.assertEqual(self.store.pending("english-journey"), [])
        a, b = self.store.submit_batch([self.candidate, self.candidate], "dot")
        self.assertEqual(a, b)
        self.assertEqual(a["ingest_seq"], 1)
        with self.assertRaises(LookupError): self.store.published_record(a["id"])
        approved = self.store.review(a["id"], True, "human")
        self.assertEqual(self.store.published_record(a["id"]), approved)
        self.assertEqual(self.store.pending("english-journey"), [])
    def test_arandu_only_synthetic(self):
        a = dict(schema_version="0.3",project="arandu",kind="legal_fixture",origin="demo",rights={"basis":"synthetic"},payload={"title":"fictional","document_ref":"DEMO","evidence":"Not real law","synthetic":False})
        with self.assertRaises(ValueError): self.store.submit(a,"dot")
        a["payload"]["synthetic"] = True
        self.assertEqual(self.store.submit(a,"dot")["status"],"pending")
if __name__ == '__main__': unittest.main()
