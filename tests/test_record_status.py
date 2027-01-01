# @funcion Consultar el estado por ID
# @criterio El emisor obtiene un recibo acotado al proyecto sin exponer el contenido ni publicar.
# @riesgo Alto
# @archivos src/dot_artifact_bridge/projects.py projects/server.py
from pathlib import Path
import tempfile
import unittest
from contextlib import closing
from dot_artifact_bridge.projects import Projects


class Receipt(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store = Projects(Path(tmp.name))
        self.pid, self.other = [
            self.store.create(name, "Decisiones", {"nota": "text"}, "Local")["id"]
            for name in ("A", "B")]
        self.rid = self.store.propose(self.pid, {"nota": "privado"})["id"]

    def test_lifecycle(self):
        read = self.store.record_status
        row = read(self.pid, self.rid)
        self.assertEqual(set(row), {"id", "created", "reviewed", "status", "publication_seq"})
        self.assertEqual((row["id"], row["status"], row["reviewed"], row["publication_seq"]),
                         (self.rid, "pending", None, None))
        self.assertEqual(read(self.pid, self.rid), row)
        self.assertEqual(len(self.store.pending(self.pid)), 1)
        self.store.review(self.pid, self.rid, "approve")
        result = read(self.pid, self.rid)
        self.assertEqual((result["status"], result["publication_seq"]), ("approved", 1))
        self.assertTrue(result["reviewed"])
        self.assertEqual(self.store.approved(self.pid)[0]["id"], self.rid)

    def test_rejection_is_final(self):
        self.store.review(self.pid, self.rid, "reject")
        row = self.store.record_status(self.pid, self.rid)
        self.assertEqual(row["status"], "rejected")
        self.assertIsNone(row["publication_seq"])
        self.assertTrue(row["reviewed"])
        self.assertEqual(self.store.approved(self.pid), [])
        with self.assertRaises(ValueError):
            self.store.review(self.pid, self.rid, "approve")

    def test_no_cross_project_or_unknown_record(self):
        for pid, rid in [(self.other, self.rid), (self.pid, "0"*64), (self.pid, "")]:
            with self.subTest(pid=pid), self.assertRaisesRegex(ValueError, "Unknown proposal"):
                self.store.record_status(pid, rid)

    def test_inconsistent_record_fails_closed(self):
        with closing(self.store.connect()) as db, db:
            db.execute("UPDATE proposals SET status='approved'")
        with self.assertRaises(ValueError):
            self.store.record_status(self.pid, self.rid)
