# @funcion Ventana de decisiones
# @criterio No mezclar proyectos ni permitir otra decisión desde el historial. Mantener ambos idiomas.
# @riesgo Alto
# @archivos review-ui/revisar_propuestas/app.py review-ui/revisar_propuestas/i18n.py
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from revisar_propuestas.backend import ReviewService


class DecisionView(unittest.TestCase):
    def setUp(self):
        try:
            import tkinter as tk
            self.root = tk.Tk()
        except (ImportError, RuntimeError) as exc:
            self.skipTest(str(exc))
        except tk.TclError as exc:
            self.skipTest(str(exc))
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        from revisar_propuestas.app import App
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        service = ReviewService.from_directory(tmp.name)
        self.store = service.store
        self.pid, self.other = [self.store.create(n, "Control", {"usd": "number"}, "Local")["id"]
                                for n in ("A", "B")]
        self.bad, self.good = [self.store.propose(self.pid, {"usd": n})["id"] for n in (12500, 1250)]
        self.app = App(self.root, service, demo=True)
        self.app.select_project(self.pid)
        self.app.confirm = lambda *args: True

    def test_local_decisions_only(self):
        app = self.app
        app.select_pending(self.bad)
        app.decide("reject")
        app.select_pending(self.good)
        app.decide("approve")
        app.show_view("decisions")
        self.assertEqual(set(app.decision_rows), {self.bad, self.good})
        self.assertEqual(app.history_ids(), [self.good])
        self.assertEqual(app.tab_buttons["pending"].cget("text"), "Pendientes (0)")
        self.assertEqual(app.tab_buttons["history"].cget("text"), "Publicadas (1)")
        self.assertIn("1", app.rejected_count.cget("text"))
        view = app.decision_view
        self.assertFalse(view["detail"].buttons)
        view["tree"].selection_set(self.bad)
        self.root.update()
        self.assertIn("Rechazada", view["detail"].title.cget("text"))
        self.assertIn("12.500", view["detail"].value_texts())
        self.assertIn("Rechazada", view["tree"].item(self.bad, "values"))
        app.set_language("en")
        self.assertIn("Rejected", app.decision_view["tree"].item(self.bad, "values"))
        app.select_project(self.other)
        self.assertFalse(app.decision_rows)
        self.assertFalse(app.decision_view["detail"].value_texts())

    def test_refresh_another_window_and_no_hidden_action(self):
        app = self.app
        app.select_pending(self.bad)
        app.show_view("decisions")
        self.assertIsNone(app.decide("approve"))
        self.store.review(self.pid, self.good, "reject")
        app.refresh(force=False)
        self.assertEqual(list(app.decision_rows), [self.good])
        self.assertEqual(self.store.record_status(self.pid, self.bad)["status"], "pending")
        self.assertEqual(app.history_ids(), [])
