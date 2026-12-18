from contextlib import closing
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

UI = Path(__file__).resolve().parents[1]
REPO = UI.parent
sys.path.insert(0, str(UI))
from revisar_propuestas import backend  # noqa: E402
from revisar_propuestas.backend import BackendError, ReviewConflict, ReviewService, seed_demo  # noqa: E402

FIELDS = {"producto": "text", "precio": "number", "fecha": "date", "oferta": "boolean"}
ROW = {"producto": "Cemento", "precio": 10, "fecha": "2026-12-17", "oferta": False}


class Backend(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.service = ReviewService.from_directory(self.folder)
        self.store = self.service.store

    def test_reuses_repository_code(self):
        server = backend.load_server()
        self.assertEqual(Path(server.__file__).resolve(), (REPO / "projects/server.py").resolve())
        self.assertTrue(callable(server.open_projects))
        self.assertEqual(Path(sys.modules[server.Projects.__module__].__file__).resolve(),
                         (REPO / "src/dot_artifact_bridge/projects.py").resolve())

    def test_default_store_uses_open_projects(self):
        if os.name == "nt":
            self.skipTest("Windows uses LOCALAPPDATA and ACLs; covered by the packaged selftest")
        with mock.patch.dict(os.environ, {"HOME": str(self.folder)}):
            service = ReviewService.default()
            self.assertEqual(Path(service.location), self.folder / "DotArtifactBridge" / "projects-v1")
            self.assertEqual(service.projects(), [])

    def test_counts_and_review(self):
        pid = self.store.create("Obra", "Comparar", FIELDS, "Planilla")["id"]
        rid = self.store.propose(pid, ROW)["id"]
        self.assertEqual(self.service.projects(), [{"id": pid, "name": "Obra", "pending": 1}])
        self.assertEqual(self.service.decide(pid, rid, "approve"),
                         {"id": rid, "status": "approved", "publication_seq": 1})
        with self.assertRaises(ReviewConflict):
            self.service.decide(pid, rid, "reject")
        with self.assertRaises(ReviewConflict):
            self.service.decide(pid, "0" * 64, "approve")
        with self.assertRaises(ValueError):
            self.service.decide(pid, rid, "delete")
        self.assertEqual([r["values"] for r in self.service.approved(pid)], [ROW])
        self.assertEqual(self.service.pending(pid), [])

    def test_integrity_errors_are_reported(self):
        pid = self.store.create("Obra", "Comparar", FIELDS, "Planilla")["id"]
        self.store.propose(pid, ROW)
        with closing(sqlite3.connect(self.store.path)) as db, db:
            db.execute("UPDATE proposals SET body=?", ('{"producto":"Otro"}',))
        self.assertEqual(self.service.projects()[0]["pending"], None)
        with self.assertRaises(BackendError) as caught:
            self.service.pending(pid)
        self.assertEqual(caught.exception.kind, "integrity")

    def test_open_errors_are_classified(self):
        def fail():
            raise PermissionError("Private user directory required")
        with self.assertRaises(BackendError) as caught:
            ReviewService(fail).projects()
        self.assertEqual(caught.exception.kind, "permission")
        self.assertEqual(backend._classify(sqlite3.OperationalError("locked")).kind, "storage")

    def test_demo_seed(self):
        seed_demo(self.store)
        projects = self.service.projects()
        self.assertEqual(len(projects), 2)
        self.assertTrue(all(item["pending"] for item in projects))
        self.assertTrue(all(self.service.approved(item["id"]) for item in projects))


if __name__ == "__main__":
    unittest.main()
