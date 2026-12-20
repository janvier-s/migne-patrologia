import unittest
from read_corners import to_int


class ReadCornersTest(unittest.TestCase):
    def test_to_int_keeps_digits_only(self):
        self.assertEqual(to_int(" 647\n"), 647)
        self.assertEqual(to_int("6,47"), 647)

    def test_to_int_rejects_empty_or_too_long(self):
        self.assertIsNone(to_int(""))
        self.assertIsNone(to_int("abc"))
        self.assertIsNone(to_int("1234567"))


if __name__ == "__main__":
    unittest.main()
