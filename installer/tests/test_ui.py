"""La ventana real, en modo sincrónico (sin hilos), sobre una computadora simulada."""
import json
import unittest

from helpers import Machine
from bridge_setup import SERVER_NAME
from bridge_setup.center import Center

try:
    import tkinter as tk
    _root = tk.Tk()
    _root.destroy()
    DISPLAY = True
except Exception:  # noqa: BLE001
    DISPLAY = False


@unittest.skipUnless(DISPLAY, "sin pantalla disponible")
class Window(unittest.TestCase):
    def setUp(self):
        from bridge_setup.ui import CenterWindow
        self.m = Machine()
        self.addCleanup(self.m.cleanup)
        self.desktop = self.m.claude_desktop_msix({"mcpServers": {}})
        self.m.codex("")
        self.m.chatgpt()
        self.center = Center(self.m.env(install=False))
        self.root = tk.Tk()
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.window = CenterWindow(self.root, self.center, lang="es", sync=True, welcome=True)

    def chip(self, key):
        return self.window.apps[key]["chip"].cget("text")

    def test_missing_header_image_keeps_controls_available(self):
        from unittest.mock import patch
        with patch("bridge_setup.ui.tk.PhotoImage", side_effect=tk.TclError("unavailable")):
            self.window.set_language("en")
        self.assertIsNone(self.window.header_logo)
        self.assertTrue(self.window.refresh_button.winfo_manager())
        self.assertTrue(self.window.connect_all.winfo_manager())

    def test_initial_state_and_server_check(self):
        self.assertEqual(self.chip("claude_desktop"), "Lista para conectar")
        self.assertEqual(self.chip("claude_code"), "No encontrada")
        self.assertTrue(self.window.connect_all.winfo_manager())
        self.assertTrue(self.window.health["ok"], self.window.health)
        self.assertEqual(self.window.apps["chatgpt"]["scope"].cget("text").split(".")[0],
                         "Alcance: conversaciones que corren en esta computadora")

    def test_connect_all_then_disconnect_one(self):
        self.window.connect_ready()
        self.assertEqual([self.chip(k) for k in ("claude_desktop", "codex", "chatgpt")], ["Conectada"] * 3)
        self.assertIn("Cerrá y volvé a abrir Claude Desktop", self.window.notes["claude_desktop"])
        self.assertFalse(self.window.connect_all.winfo_manager())
        self.assertIn("bridge_status", self.window.prompt)
        self.assertIn("Claude Desktop", self.window.local_hint.cget("text"))
        self.window.act("claude_desktop", "disconnect")
        self.assertEqual(self.chip("claude_desktop"), "Lista para conectar")
        self.assertNotIn(SERVER_NAME, json.loads(self.desktop.read_text())["mcpServers"])

    def test_blocked_shows_plain_instruction(self):
        self.m.processes = [r"C:\Program Files\WindowsApps\Claude_1.0_x64__pzs8sxrjxfjjc\app\claude.exe"]
        self.window.act("claude_desktop", "connect")
        self.assertEqual(self.chip("claude_desktop"), "Lista para conectar")
        self.assertIn("Claude Desktop está abierto", self.window.status.cget("text"))
        self.assertEqual(json.loads(self.desktop.read_text()), {"mcpServers": {}})

    def test_claude_connect_waits_and_can_cancel(self):
        self.m.processes = [r"C:\Program Files\WindowsApps\Claude_1\app\claude.exe"]
        w = self.window
        w._claude_click()
        self.assertTrue(w.waiting)
        w._claude_click()
        self.assertFalse(w.waiting)
        w._retry_claude()
        self.assertNotIn(SERVER_NAME, json.loads(self.desktop.read_text())["mcpServers"])
        w._claude_click()
        self.m.processes = []
        w._retry_claude()
        self.assertEqual(self.chip("claude_desktop"), "Conectada")
        self.assertEqual(self.chip("codex"), "Lista para conectar")
        self.assertFalse(w.waiting)

    def test_guide_resumes_in_other_language(self):
        w = self.window
        w.inputs[0].current(1)
        w.inputs[1].current(2)
        w._guide()
        self.assertIn("Conservá tu Dot", w.hint.cget("text"))
        w.set_language("en")
        self.assertEqual(w.choices, [1, 2])
        self.assertIn("Artifact: Missing", w.prompt)
        self.assertNotIn("sqlite", w.prompt)

    def test_return_from_another_app_preserves_claude_and_detects_codex(self):
        w = self.window
        w.act("claude_desktop", "connect")
        original = self.desktop.read_bytes()
        w.inputs[0].current(2)
        w.inputs[1].current(1)
        w._guide()
        self.assertIn("Codex", w.prompt)
        self.center.act("codex", "connect")
        w.away = True
        w._focus_in(None)
        self.assertFalse(w.busy)
        self.assertEqual(w.choices, [2, 1])
        self.assertEqual(self.chip("codex"), "Conectada")
        self.assertEqual(self.chip("claude_desktop"), "Conectada")
        self.assertEqual(self.desktop.read_bytes(), original)
        self.assertIn("bridge_status", w.prompt)

    def test_language_switch(self):
        self.window.set_language("en")
        self.assertEqual(self.chip("codex"), "Ready to connect")
        self.assertEqual(self.window.connect_all.cget("text"), "Connect all ready apps")

    def test_projects_and_previous_texts(self):
        texts = [w.cget("text") for w in self.window.rows["projects"]["detail"].winfo_children()]
        self.assertEqual(texts, ["Todavía no hay proyectos locales. Podés conservar tu Dot y tu Artifact si ya existen."])
        prev = [w.cget("text") for w in self.window.rows["previous"]["detail"].winfo_children()]
        self.assertEqual(prev, ["No hay instalaciones anteriores."])


if __name__ == "__main__":
    unittest.main()
