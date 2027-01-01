# @funcion Flags privados por etapa
# @criterio Registrar función, etapa y tipo de error sin valores ni mensajes privados.
# @riesgo Alto
# @archivos src/dot_artifact_bridge/projects.py
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from dot_artifact_bridge.projects import Projects


class Flags(unittest.TestCase):
    def test_private_and_optional(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = Projects(root)
            pid = store.create("PRIVADO", "Evaluar", {"monto": "number"}, "Local")["id"]
            with patch.dict(os.environ, BRIDGE_QA_DIR=str(root)):
                self.assertEqual(store.counts(pid)["approved"], 0)
                with self.assertRaises(ValueError):
                    store.record_status(pid, "PRIVADO")
            raw = (root / "recorrido.log").read_text(encoding="utf-8")
            self.assertNotIn("PRIVADO", raw)
            self.assertNotIn(pid, raw)
            events = [json.loads(line) for line in raw.splitlines()]
            self.assertIn({"function": "Projects.counts", "step": "ok"}, events)
            self.assertEqual(events[-1], {"function": "Projects.record_status",
                                         "step": "error", "error": "ValueError"})

    def test_unavailable_trace_does_not_change_a_decision(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Projects(Path(tmp))
            pid = store.create("Demo", "Evaluar", {"monto": "number"}, "Local")["id"]
            rid = store.propose(pid, {"monto": 1250})["id"]
            with patch.dict(os.environ, BRIDGE_QA_DIR=str(store.path)):
                self.assertEqual(store.review(pid, rid, "reject")["status"], "rejected")
            self.assertIsNone(store.record_status(pid, rid)["publication_seq"])
