import re
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from revisar_propuestas import formatting as fmt  # noqa: E402
from revisar_propuestas import i18n  # noqa: E402


class Formatting(unittest.TestCase):
    def test_literal_text(self):
        self.assertEqual(fmt.safe_text("<b>hola</b> https://x.invalid"), "<b>hola</b> https://x.invalid")
        self.assertEqual(fmt.safe_text("a\u202eb\x00c\nd"), "a\\u202eb\\u0000c\\u000ad")
        self.assertEqual(fmt.safe_text("abcdefghij", 5), "abcd…")

    def test_numbers_are_exact(self):
        self.assertEqual(fmt.format_number(1234567.25, "es"), "1.234.567,25")
        self.assertEqual(fmt.format_number(1234567.25, "en"), "1,234,567.25")
        self.assertEqual(fmt.format_number(-1234, "es"), "-1.234")
        self.assertEqual(fmt.format_number(0.1 + 0.2, "en"), "0.30000000000000004")
        self.assertEqual(fmt.format_number(1e20, "es"), "1e+20")
        self.assertEqual(fmt.format_number(999, "es"), "999")
        self.assertEqual(fmt.format_number(2**53 - 1, "en"), "9,007,199,254,740,991")

    def test_values(self):
        self.assertEqual(fmt.format_value("boolean", True, "es"), "Sí")
        self.assertEqual(fmt.format_value("boolean", False, "en"), "No")
        self.assertEqual(fmt.format_value("date", "2026-12-17", "es"), "17 dic 2026  (2026-12-17)")
        self.assertEqual(fmt.format_value("date", "2026-12-17", "en", short=True), "17 Dec 2026")
        self.assertEqual(fmt.format_value("date", "no-date", "en"), "no-date")
        self.assertEqual(fmt.format_value("text", None, "en"), "—")

    def test_order_and_summary(self):
        fields = {"fecha": "date", "moneda": "text", "oferta": "boolean", "precio": "number", "producto": "text"}
        self.assertEqual(list(fmt.ordered_fields(fields)), ["moneda", "producto", "precio", "fecha", "oferta"])
        values = {"fecha": "2026-12-16", "moneda": "ARS", "oferta": False, "precio": 9420, "producto": "Hierro"}
        self.assertEqual(fmt.summary(fields, values, "es"), "Hierro · 9.420 · 16 dic 2026")

    def test_timestamp_and_labels(self):
        self.assertRegex(fmt.format_timestamp("2026-12-17 22:15:00", "es"), r"^\d{1,2} \w{3} 2026, \d\d:\d\d$")
        self.assertEqual(fmt.format_timestamp("roto", "es"), "roto")
        self.assertEqual(fmt.humanize("precio_unitario"), "Precio unitario")
        self.assertEqual(fmt.type_label("en", "boolean"), "yes / no")


class Translations(unittest.TestCase):
    def test_same_keys_and_placeholders(self):
        es, en = i18n.STRINGS["es"], i18n.STRINGS["en"]
        self.assertEqual(set(es), set(en))
        for key in es:
            self.assertEqual(set(re.findall(r"{(\w+)}", es[key])), set(re.findall(r"{(\w+)}", en[key])), key)

    def test_detection(self):
        self.assertIn(i18n.detect_language(), i18n.LANGS)


if __name__ == "__main__":
    unittest.main()
