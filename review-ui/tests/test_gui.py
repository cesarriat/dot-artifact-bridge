"""Prueba la ventana real (necesita pantalla; en Linux sin escritorio usar xvfb-run)."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    import tkinter as tk
    _root = tk.Tk()
    _root.destroy()
    DISPLAY = True
except Exception:  # noqa: BLE001
    DISPLAY = False

from revisar_propuestas.backend import ReviewService, seed_demo  # noqa: E402
from revisar_propuestas.settings import MemorySettings  # noqa: E402

FIELDS = {"nota": "text", "valor": "number"}


@unittest.skipUnless(DISPLAY, "sin pantalla disponible")
class Window(unittest.TestCase):
    def setUp(self):
        from revisar_propuestas.app import App
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.service = ReviewService.from_directory(folder.name)
        self.store = self.service.store
        seed_demo(self.store)
        self.root = tk.Tk()
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.settings = MemorySettings("es")
        self.app = App(self.root, self.service, lang="es", settings=self.settings, demo=True)
        self.answers = []
        self.app.confirm = lambda decision, project, record: self.answers.pop(0)
        self.pid = next(p["id"] for p in self.service.projects() if p["name"].startswith("Precios"))
        self.app.select_project(self.pid)
        self.root.update()

    def pending(self):
        return [r["id"] for r in self.store.pending(self.pid)]

    def test_lists_projects_and_pending(self):
        self.assertEqual(len(self.app.side_tree.get_children()), 2)
        self.assertEqual(self.app.pending_ids(), self.pending())
        self.assertEqual(self.app.tab_buttons["pending"].cget("text"), "Pendientes (2)")
        self.assertEqual(len(self.app.history_ids()), 2)

    def test_cancel_in_dialog_keeps_state(self):
        before = self.pending()
        self.app.select_pending(before[0])
        self.answers.append(False)
        self.assertIsNone(self.app.decide("approve"))
        self.assertEqual(self.pending(), before)
        self.assertIn("sigue pendiente", self.app.status_text())

    def test_cancel_button_clears_selection(self):
        before = self.pending()
        self.app.select_pending(before[0])
        self.app.pending_view["detail"].cancel_button.invoke()
        self.assertEqual(self.app.pending_view["tree"].selection(), ())
        self.assertEqual(self.pending(), before)
        self.assertTrue(self.app.pending_view["detail"].approve_button.instate(["disabled"]))

    def test_buttons_need_a_selection(self):
        self.app.cancel_selection()
        self.assertIsNone(self.app.decide("approve"))
        self.assertEqual(self.answers, [])

    def test_approve_publishes_and_moves_on(self):
        first, second = self.pending()
        self.app.select_pending(first)
        self.answers.append(True)
        result = self.app.decide("approve")
        self.assertEqual(result["publication_seq"], 3)
        self.assertEqual(self.pending(), [second])
        self.assertEqual(self.app.pending_view["tree"].selection(), (second,))
        self.assertIn("n.º 3", self.app.status_text())
        self.assertEqual(self.app.history_ids()[0], first)

    def test_reject(self):
        first, second = self.pending()
        self.app.select_pending(second)
        self.answers.append(True)
        self.assertEqual(self.app.decide("reject")["status"], "rejected")
        self.assertEqual(self.pending(), [first])
        self.assertNotIn(second, self.app.history_ids())

    def test_conflict_refreshes_without_retry(self):
        first, _ = self.pending()
        self.app.select_pending(first)
        self.store.review(self.pid, first, "reject")  # otra ventana decidió antes
        self.answers.append(True)
        self.assertIsNone(self.app.decide("approve"))
        self.assertNotIn(first, self.app.pending_ids())
        self.assertNotIn(first, self.app.history_ids())
        self.assertIn("ya no estaba pendiente", self.app.status_text())

    def test_new_proposals_appear_on_refresh(self):
        project = self.store.create("Notas", "Probar", FIELDS, "Ninguno")
        self.store.propose(project["id"], {"nota": "nueva", "valor": 1})
        self.app.refresh(force=False)
        self.assertIn(project["id"], self.app.side_tree.get_children())

    def test_values_are_literal(self):
        rid = self.pending()[-1]
        self.app.select_pending(rid)
        texts = self.app.pending_view["detail"].value_texts()
        self.assertIn("Ladrillo hueco 12x18x33 <b>texto literal</b> https://ejemplo.invalid", texts)
        self.assertIn("1.234.567,25", texts)
        record = dict(self.app.pending_rows[rid], values=dict(self.app.pending_rows[rid]["values"],
                                                                  producto="x\u202ey"))
        self.app.pending_view["detail"].show(self.app.project, record, False)
        self.assertIn("x\\u202ey", self.app.pending_view["detail"].value_texts())

    def test_language_switch_keeps_place(self):
        rid = self.pending()[0]
        self.app.select_pending(rid)
        self.app.set_language("en")
        self.assertEqual(self.settings.language(), "en")
        self.assertEqual(self.root.title(), "Review proposals · DEMO")
        self.assertEqual(self.app.project_id, self.pid)
        self.assertEqual(self.app.pending_view["tree"].selection(), (rid,))
        self.assertEqual(self.app.pending_view["detail"].approve_button.cget("text"), "Approve")

    def test_real_dialog_defaults_to_cancel(self):
        from revisar_propuestas.app import ConfirmDialog
        # Windows only activates a transient dialog when its parent is visible.
        self.root.deiconify()
        self.root.update()
        rid = self.pending()[0]
        dialog = ConfirmDialog(self.app, "approve", self.app.project, self.app.pending_rows[rid])
        dialog.update()
        self.assertEqual(dialog.focus_lastfor(), dialog.cancel_button)
        dialog.cancel()
        self.assertFalse(dialog.result)
        dialog = ConfirmDialog(self.app, "reject", self.app.project, self.app.pending_rows[rid])
        self.assertEqual(dialog.confirm_button.cget("text"), "Sí, rechazar")
        dialog.accept()
        self.assertTrue(dialog.result)
        self.assertEqual(self.pending()[0], rid)  # el diálogo solo responde; no decide


@unittest.skipUnless(DISPLAY, "sin pantalla disponible")
class States(unittest.TestCase):
    def make(self, service):
        from revisar_propuestas.app import App
        root = tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        return App(root, service, lang="en", settings=MemorySettings("en"))

    def test_empty_store(self):
        with tempfile.TemporaryDirectory() as folder:
            app = self.make(ReviewService.from_directory(folder))
            self.assertEqual(app.message_view["title"].cget("text"), "No projects yet")

    def test_open_error_offers_retry(self):
        calls = []

        def opener():
            calls.append(1)
            raise PermissionError("Private user directory required")
        app = self.make(ReviewService(opener))
        self.assertEqual(app.message_view["title"].cget("text"), "Your projects could not be opened")
        self.assertIn("Private user directory required", app.message_view["body"].cget("text"))
        self.assertTrue(app.message_view["retry"].winfo_manager())
        app.message_view["retry"].invoke()
        self.assertEqual(len(calls), 2)


if __name__ == "__main__":
    unittest.main()
