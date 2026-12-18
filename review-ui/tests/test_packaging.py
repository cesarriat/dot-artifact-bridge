import filecmp
from pathlib import Path
import re
import sys
import tempfile
import unittest

UI = Path(__file__).resolve().parents[1]
REPO = UI.parent
sys.path.insert(0, str(UI / "packaging"))
import build  # noqa: E402


class Packaging(unittest.TestCase):
    def test_stage_copies_original_backend(self):
        with tempfile.TemporaryDirectory() as folder:
            target = build.stage(Path(folder) / "bridge")
            for dest, src in build.BACKEND.items():
                self.assertTrue(filecmp.cmp(target / dest, REPO / src, shallow=False), src)
            self.assertIn("projects/server.py", (target / "SOURCES.txt").read_text())

    def test_no_backend_copy_in_sources(self):
        names = {p.name for p in (UI / "revisar_propuestas").glob("*.py")}
        self.assertFalse(names & {"projects.py", "server.py", "windows_home.py"})

    def test_installer_creates_shortcuts_without_admin(self):
        iss = (UI / "packaging" / "windows" / "installer.iss").read_text(encoding="utf-8")
        self.assertIn("PrivilegesRequired=lowest", iss)
        self.assertIn('#define AppName "Revisar propuestas"', iss)
        self.assertRegex(iss, r'Name: "\{autodesktop\}\\\{#AppName\}"')
        self.assertRegex(iss, r'Name: "\{autoprograms\}\\\{#AppName\}"')
        self.assertIn("Spanish.isl", iss)

    def test_versions_match(self):
        spec = (UI / "packaging" / "revisar_propuestas.spec").read_text(encoding="utf-8")
        self.assertIn('name="Revisar propuestas.app"', spec)
        self.assertRegex(build.version(), r"^\d+\.\d+\.\d+$")
        workflow = (REPO / ".github" / "workflows" / "review-ui.yml").read_text(encoding="utf-8")
        for path in build.BACKEND.values():
            self.assertIn(path, workflow)
        self.assertTrue(re.search(r"pyinstaller==\d", workflow))

    def test_icons_present(self):
        for name in ("icon.png", "icon.ico", "icon.icns"):
            self.assertGreater((UI / "assets" / name).stat().st_size, 1000, name)


if __name__ == "__main__":
    unittest.main()
