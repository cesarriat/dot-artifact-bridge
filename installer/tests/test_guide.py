import itertools
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge_setup.guide import route, GUIDE, OPTIONS


class GuideTest(unittest.TestCase):
    def test_all_starting_points(self):
        for lang, count, dot, art in itertools.product(OPTIONS, [None, 0, 2], range(3), range(3)):
            with self.subTest(lang=lang, count=count, dot=dot, artifact=art):
                title, step, prompt = route(count, dot, art, lang)
                self.assertIn(title, prompt)
                self.assertIn(GUIDE, prompt)
                self.assertIn("Dot: " + OPTIONS[lang][dot], prompt)
                self.assertIn("Artifact: " + OPTIONS[lang][art], prompt)
                self.assertTrue(step)

    def test_reuse_and_unknown(self):
        self.assertIn("Conservá ambos", route(1, 1, 1, "es")[1])
        self.assertIn("Conservá tu Dot", route(0, 1, 2, "es")[1])
        self.assertIn("Conservá tu Artifact", route(1, 2, 1, "es")[1])
        self.assertIn("chatgpt.com/dots", route(1, 2, 1, "es")[2])
        self.assertIn("Artifact privado", route(1, 1, 2, "es")[2])
        self.assertIn("Empezá por", route(0, 2, 2, "es")[1])
        self.assertIn("sin verificar", route(None, 0, 0, "es")[0])
        self.assertNotEqual(route(None, 0, 0, "es"), route(0, 0, 0, "es"))
