"""Offline checks of distribution boundaries, without a tunnel or credentials."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("pilot_runner", ROOT / "scripts/test_pilot.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class SetupBoundaries(unittest.TestCase):
    def test_plan_and_manifests(self):
        with ZipFile(ROOT / "downloads/bridge-local.zip") as z:
            steps = json.loads(z.read("bridge-local/deploy/setup-plan.json"))["steps"]
        self.assertEqual([s["id"] for s in steps if not s["requires_human"]], ["prepare", "check"])
        self.assertTrue(all(s["command"] is None for s in steps[3:]))
        with ZipFile(ROOT / "downloads/bridge-onboarding-plugin.zip") as z:
            for path in ["plugin.json", ".claude-plugin/plugin.json"]:
                self.assertEqual(json.loads(z.read(path))["name"], "bridge-onboarding")
            self.assertNotIn(".mcp.json", z.namelist())

    def test_exit_and_timeout(self):
        self.assertEqual(runner.bounded([sys.executable, "-c", "raise SystemExit(3)"]), 3)
        self.assertEqual(runner.bounded([sys.executable, "-c", "import time; time.sleep(30)"], 0.4), 124)

    @unittest.skipUnless(sys.platform == "win32", "Windows ACL")
    def test_windows_private_home(self):
        import subprocess
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "private home"
            root.mkdir()
            command = ["powershell.exe", "-NonInteractive", "-NoProfile", "-File",
                       str(ROOT / "scripts/private_home.ps1"), str(root)]
            subprocess.run([*command, "-Fresh"], check=True, timeout=20)
            (root / "sentinel").touch()
            subprocess.run(command, check=True, timeout=20)
