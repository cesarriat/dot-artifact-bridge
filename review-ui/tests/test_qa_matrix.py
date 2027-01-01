"""Run the acceptance matrix in CI without modifying any workspace diagnostics."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class Matrix(unittest.TestCase):
    def test_private_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, str(ROOT / "scripts/qa_decisions.py"),
                                     "--check", "--output", tmp], cwd=ROOT, timeout=100)
            flags = json.loads((Path(tmp) / "flags.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(flags), 5)
            self.assertFalse([f for f in flags if f["step"] == "error"], flags)
            self.assertEqual(result.returncode, int(any(f["step"] == "incomplete" for f in flags)))
            events = (Path(tmp) / "recorrido.log").read_text(encoding="utf-8").splitlines()
            self.assertTrue(events)
            for line in events:
                self.assertLessEqual(set(json.loads(line)), {"function", "step", "error"})
