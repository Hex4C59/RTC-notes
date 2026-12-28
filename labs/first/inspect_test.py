import unittest
from inspect_bytes import split


class TestSplit(unittest.TestCase):
    def test_every_boundary(self):
        data = b"\x00\x03abc"
        for i in range(len(data)):
            self.assertEqual(split(data[:i]), (None, data[:i]))
        self.assertEqual(split(data), (b"abc", b""))

    def test_two_and_empty(self):
        self.assertEqual(split(b"\0\0\0\1x"), (b"", b"\0\1x"))
        self.assertEqual(split(b"\0\1a\0\1b"), (b"a", b"\0\1b"))

    def test_limit(self):
        self.assertEqual(split(b"\4\0" + b"a" * 1024), (b"a" * 1024, b""))
        with self.assertRaises(ValueError):
            split(b"\4\1")


if __name__ == "__main__":
    unittest.main()
