"""Offline checks for the local package, registration and stdio server."""
import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("setup_bridge", ROOT / "scripts/setup_bridge.py")
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class LocalInstall(unittest.TestCase):
    def test_archives_and_private_configs(self):
        subprocess.run([sys.executable, "scripts/package_onboarding.py", "--check"], cwd=ROOT, check=True)
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder) / "Bridge test"
            home.mkdir()
            with ZipFile(ROOT / "downloads/bridge-local.zip") as archive:
                archive.extractall(home)
            root = home / "bridge-local"
            runner = home / "bridge.py"
            runner.write_bytes((root / "scripts/local_runtime.py").read_bytes())
            (home / "dot_artifact_bridge").mkdir()
            for name in setup.MODULES:
                path = Path("dot_artifact_bridge") / (name + ".py")
                (home / path).write_bytes((root / "src" / path).read_bytes())
            catalog = setup.generate(home, Path(sys.executable), runner)
            plugin = catalog / setup.NAME
            for vendor in ("claude", "codex"):
                meta = json.loads((plugin / ("." + vendor + "-plugin/plugin.json")).read_bytes())
                self.assertEqual(meta["name"], setup.NAME)
            server = json.loads((plugin / ".mcp.json").read_bytes())["mcpServers"]["bridge-local"]
            self.assertEqual(server["args"], ["-I", str(runner), "serve"])
            subprocess.run([server["command"], "-I", str(runner), "check"], check=True, timeout=45)
            with sqlite3.connect(home / "synthetic/bridge-synthetic-pilot.sqlite3") as db:
                self.assertEqual(db.execute("SELECT count(*) FROM records").fetchone()[0], 0)
            db.close()
            with patch.object(setup.shutil, "which", return_value="client"), patch.object(setup.subprocess, "run") as run:
                for client in ("claude", "codex"):
                    setup.register(client, catalog)
                    setup.register(client, catalog)
                self.assertEqual(run.call_count, 4)

    def test_refuse_existing_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            old = Path(folder) / "old.db"
            old.write_bytes(b"preserve")
            result = subprocess.run([sys.executable, "-I", "scripts/setup_bridge.py", "--home", folder],
                                    cwd=ROOT, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(list(Path(folder).iterdir()), [old])
            self.assertEqual(old.read_bytes(), b"preserve")
