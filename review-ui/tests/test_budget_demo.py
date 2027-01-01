# @funcion Demo de presupuesto
# @criterio Aislar la base real y mostrar íntegros los dos importes en ambos idiomas.
# @riesgo Alto
# @archivos review-ui/revisar_propuestas/backend.py review-ui/revisar_propuestas/__main__.py review-ui/revisar_propuestas/formatting.py
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from revisar_propuestas.backend import demo_service, ReviewService
from revisar_propuestas.formatting import decision_summary


class BudgetDemo(unittest.TestCase):
    def test_isolated_and_replayable(self):
        with patch.object(ReviewService, "default", side_effect=AssertionError("real store")):
            for lang in ("es", "en"):
                service = demo_service(budget=True, lang=lang)
                try:
                    pid = service.projects()[0]["id"]
                    self.assertEqual(service.counts(pid), dict(approved=1, pending=1, rejected=1))
                    self.assertEqual([r["values"]["usd"] for r in service.approved(pid)], [1250])
                    rows = {row["status"]: row for row in service.decisions(pid)}
                    self.assertEqual(rows["rejected"]["values"]["usd"], 12500)
                    self.assertIsNone(rows["rejected"]["publication_seq"])
                    self.assertEqual(service.pending(pid)[0]["values"]["usd"], 850)
                finally:
                    service.demo_folder.cleanup()
                self.assertFalse(Path(service.demo_folder.name).exists())

    def test_amount_first(self):
        fields = {"item": "text", "usd": "number"}
        for lang, large, small in (("es", "12.500", "1.250"), ("en", "12,500", "1,250")):
            for amount, expected in ((12500, large), (1250, small)):
                values = {"item": "Design", "usd": amount}
                self.assertEqual(decision_summary(fields, values, lang), "USD " + expected)
