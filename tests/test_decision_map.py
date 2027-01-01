"""Check that the offline workflow reflects the Bridge publication boundary."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

DOCS = Path(__file__).resolve().parents[1] / "docs"
CHROME = os.getenv("BRIDGE_TEST_CHROME") or (os.getenv("GITHUB_ACTIONS") and shutil.which("google-chrome"))


class DecisionMap(unittest.TestCase):
    def test_approved_route_only(self):
        spec = json.loads((DOCS / "bridge.workflow.json").read_text(encoding="utf-8"))
        html = (DOCS / "bridge.html").read_text(encoding="utf-8")
        self.assertIn(spec["meta"]["repository"]["revision"], html)
        for node in spec["nodes"]:
            self.assertIn(f'data-node-id="{node["id"]}"', html)
        edges = {(e["from"], e["to"]) for e in spec["edges"]}
        self.assertEqual({a for a, b in edges if b == "feed"}, {"approve"})
        self.assertEqual({b for a, b in edges if a == "reject"}, {"history"})
        self.assertIn(("feed", "readback"), edges)

    @unittest.skipUnless(CHROME, "Chrome not configured")
    def test_chrome_offline(self):
        html = (DOCS / "bridge.html").read_text(encoding="utf-8")
        probe = """<script>
        window.addEventListener('load', () => {
            const root = document.documentElement;
            const theme = root.dataset.theme;
            document.querySelector('#btn-theme').click();
            const nodes = [...document.querySelectorAll('svg [data-node-id]')];
            const visible = nodes.every(node => node.getBoundingClientRect().width > 0);
            if (root.dataset.theme !== theme && nodes.length === 10 && visible) {
                root.setAttribute('data-bridge-verified','yes');
            }
        });
        </script>"""
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "smoke.html"
            page.write_text(html.replace("</body>", probe + "</body>"), encoding="utf-8")
            run = subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-first-run",
                                  "--disable-background-networking", "--window-size=1366,900",
                                  f"--user-data-dir={tmp}/profile", "--dump-dom", page.as_uri()],
                                 capture_output=True, timeout=45)
            self.assertEqual(run.returncode, 0, run.stderr[-800:])
            self.assertTrue(b'data-bridge-verified="yes"' in run.stdout, "Map did not initialize")
