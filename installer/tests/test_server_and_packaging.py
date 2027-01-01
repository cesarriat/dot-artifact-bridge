import filecmp
import json
import os
import subprocess
import sys
import unittest
import zipfile

from helpers import INSTALLER, REPO, Machine
from bridge_setup.inventory import server_health

sys.path.insert(0, str(INSTALLER / "packaging"))
import build  # noqa: E402


class Server(unittest.TestCase):
    def test_server_answers_like_a_client_sees_it(self):
        m = Machine()
        self.addCleanup(m.cleanup)
        health = server_health(m.env(install=False))
        self.assertTrue(health["ok"], health)
        self.assertEqual(health["tools"], ["bridge_status", "create_project", "get_project", "get_record_status",
                                           "list_approved", "list_projects",
                                           "propose_record"])
        store = (m.local if os.name == "nt" else m.home) / "DotArtifactBridge" / "projects-v1" / "projects.sqlite3"
        self.assertTrue(store.is_file())

    def test_private_status(self):
        from bridge_setup.mcp_entry import local_status, __version__
        m = Machine()
        self.addCleanup(m.cleanup)
        path = m.claude_desktop_msix({"private": "never-disclose"})
        original = path.read_bytes()
        self.assertEqual(local_status(m.env()), {"version": __version__, "scope": "local",
            "claude_desktop_config": "ready", "projects": 0, "pending": 0,
            "remote_dot": "unverified", "remote_artifact": "unverified"})
        self.assertEqual(path.read_bytes(), original)

    def test_check_flag(self):
        m = Machine()
        self.addCleanup(m.cleanup)
        env = dict(os.environ, HOME=str(m.home), LOCALAPPDATA=str(m.local), USERPROFILE=str(m.home))
        done = subprocess.run([sys.executable, str(INSTALLER / "packaging" / "launch_mcp.py"), "--check"],
                              capture_output=True, text=True, env=env, timeout=120)
        self.assertEqual(json.loads(done.stdout.strip().splitlines()[-1])["ok"], True, done.stderr)

    def test_bad_command_is_reported(self):
        m = Machine()
        self.addCleanup(m.cleanup)
        env = m.env()  # apunta a un .exe que no existe
        health = server_health(env, timeout=10)
        self.assertFalse(health["ok"])
        self.assertIn("error", health)


class Packaging(unittest.TestCase):
    def test_stage_reuses_originals(self):
        target = build.stage(INSTALLER / "build" / "bridge-test")
        self.addCleanup(lambda: __import__("shutil").rmtree(target, ignore_errors=True))
        for dest, src in build.BACKEND.items():
            self.assertTrue(filecmp.cmp(target / dest, REPO / src, shallow=False), src)
        self.assertIn("SKILL.md", build.BACKEND)
        with zipfile.ZipFile(target.parent / "skill" / "bridge-projects-skill.zip") as archive:
            self.assertIn("bridge-projects/SKILL.md", archive.namelist())

    def test_no_copies_of_existing_code(self):
        names = {p.name for p in (INSTALLER / "bridge_setup").glob("*.py")}
        self.assertFalse(names & {"projects.py", "server.py", "windows_home.py", "app.py", "theme.py"})

    def test_spec_and_installer(self):
        spec = (INSTALLER / "packaging" / "bridge_projects.spec").read_text(encoding="utf-8")
        for name in ('"BridgeProjects", False', '"RevisarPropuestas", False', '"bridge-projects-mcp", True'):
            self.assertIn(name, spec)
        iss = (INSTALLER / "packaging" / "windows" / "BridgeProjects.iss").read_text(encoding="utf-8")
        for needle in ("PrivilegesRequired=lowest", "--uninstall-cleanup", "--after-install",
                       '{autodesktop}\\Revisar propuestas', "Spanish.isl", "RunOnceId",
                       "{6F1D3B2A-8C4E-4B7A-9E21-3A5C7D9B1E42}_is1"):
            self.assertIn(needle, iss)
        self.assertNotIn("[UninstallDelete]", iss)  # los datos nunca se borran al desinstalar
        workflow = (REPO / ".github" / "workflows" / "installer.yml").read_text(encoding="utf-8")
        for path in list(build.BACKEND.values()) + [build.SKILL_ZIP]:
            self.assertIn(path.split("/")[-1], workflow)

    def test_versions(self):
        self.assertRegex(build.version(), r"^\d+\.\d+\.\d+$")


class Main(unittest.TestCase):
    def test_selftest_in_development(self):
        out = INSTALLER / "build" / "dev-selftest.txt"
        done = subprocess.run([sys.executable, str(INSTALLER / "packaging" / "launch_center.py"), "--selftest",
                               "--selftest-out", str(out)], capture_output=True, text=True, timeout=240)
        report = out.read_text(encoding="utf-8") if out.exists() else done.stderr
        if "TclError" in report and "display" in report:
            self.skipTest("sin pantalla disponible")
        self.assertEqual(done.returncode, 0, report)
        self.assertTrue(report.startswith("SELFTEST OK"), report)


if __name__ == "__main__":
    unittest.main()
