import unittest
from agree import fold, iou, classify, pair_lines
from ocrlib import Line

class T(unittest.TestCase):
    def test_fold(self): self.assertEqual(fold("Manichæi, judices"), fold("Manichaei iudices"))
    def test_iou(self):
        self.assertEqual(iou((0, 0, 1, 1), (2, 2, 1, 1)), 0.0)
        self.assertAlmostEqual(iou((0, 0, 2, 2), (0, 0, 2, 2)), 1.0)
    def test_classify(self):
        self.assertEqual(classify("abc def", "abc def"), "exact")
        self.assertEqual(classify("quae", "quæ"), "folded")
        self.assertEqual(classify("ncscio ut", "nescio ut"), "differ")
    def test_pair(self):
        k = [Line(100, 100, 800, 40, "x", 0.9)]
        v = [{"t": "x", "x": 0.1, "y": 0.1, "w": 0.8, "h": 0.04}, {"t": "far", "x": 0.0, "y": 0.9, "w": 0.1, "h": 0.04}]
        r = pair_lines(k, v, 1000, 1000)
        self.assertEqual(r[0][1]["t"], "x")
unittest.main() if __name__ == "__main__" else None
