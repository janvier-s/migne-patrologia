import unittest
from volumes import parse_volumes, is_latina, rank


class VolumesTest(unittest.TestCase):
    def test_parse_plain_and_part(self):
        self.assertEqual(parse_volumes("44"), [44])
        self.assertEqual(parse_volumes("185, pt.2"), [185])

    def test_parse_ranges_and_lists(self):
        self.assertEqual(parse_volumes("1-3"), [1, 2, 3])
        self.assertEqual(parse_volumes("1-2; v. 5"), [1, 2, 5])

    def test_parse_garbage_is_empty(self):
        self.assertEqual(parse_volumes(None), [])
        self.assertEqual(parse_volumes("Series Graeca"), [])

    def test_is_latina_excludes_graeca(self):
        self.assertTrue(is_latina("Patrologiae cursus completus : Series latina"))
        self.assertFalse(is_latina("Patrologiæ cursus completus [Series Græca] : ... omnium ss. patrum"))

    def test_rank_prefers_open_then_larger_imagecount_then_single_volume(self):
        a = {"id": "a", "restricted": True, "imagecount": 900, "volumes": [5]}
        b = {"id": "b", "restricted": False, "imagecount": 800, "volumes": [5]}
        c = {"id": "c", "restricted": False, "imagecount": 800, "volumes": [1, 2, 3, 4, 5]}
        self.assertEqual([x["id"] for x in rank([a, c, b])], ["b", "c", "a"])


if __name__ == "__main__":
    unittest.main()
