# @funcion Historial local y contadores
# @criterio Ambas decisiones, fechas, aislamiento y totales sin truncamiento.
# @riesgo Alto
# @archivos src/dot_artifact_bridge/projects.py review-ui/revisar_propuestas/backend.py
from pathlib import Path
import tempfile
import unittest
from contextlib import closing
from dot_artifact_bridge.projects import Projects


class Decisions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store = Projects(Path(tmp.name))
        self.pid, self.other = [
            self.store.create(name, "Revisar", {"precio": "number"}, "Local")["id"]
            for name in ("Precios", "Otro")]

    def test_empty(self):
        self.assertEqual(self.store.counts(self.pid), dict(pending=0, approved=0, rejected=0))
        self.assertEqual(self.store.decisions(self.pid), [])
        for fn in (self.store.counts, self.store.decisions):
            with self.assertRaises(ValueError):
                fn("desconocido")

    def test_past_fifty(self):
        ids = [self.store.propose(self.pid, {"precio": i})["id"] for i in range(106)]
        for i, rid in enumerate(ids[:52]):
            self.store.review(self.pid, rid, "approve" if i % 2 else "reject")
        self.assertEqual(self.store.counts(self.pid), dict(pending=54, approved=26, rejected=26))
        self.assertEqual(self.store.decisions(self.other), [])
        rows = self.store.decisions(self.pid)
        self.assertEqual(len(rows), 52)
        self.assertEqual(set(r["id"] for r in rows), set(ids[:52]))
        self.assertEqual([r["reviewed"] for r in rows], sorted((r["reviewed"] for r in rows), reverse=True))
        self.assertEqual({r["values"]["precio"] for r in rows if r["status"] == "rejected"},
                         set(range(0, 52, 2)))
        self.assertEqual(len(self.store.approved(self.pid)), 26)

    def test_modified_body_rejected(self):
        rid = self.store.propose(self.pid, {"precio": 1250})["id"]
        self.store.review(self.pid, rid, "reject")
        with closing(self.store.connect()) as db, db:
            db.execute("UPDATE proposals SET body='{}'")
        for fn, args in [(self.store.record_status, (self.pid, rid)), (self.store.decisions, (self.pid,))]:
            with self.assertRaises(ValueError):
                fn(*args)
