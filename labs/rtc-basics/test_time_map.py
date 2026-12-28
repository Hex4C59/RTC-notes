import unittest
from fractions import Fraction
from time_map import difference, drift, event_ms, finish, pair


class TimeTest(unittest.TestCase):
    def test_mapping(self):
        self.assertEqual(event_ms(10040, 900000, 907200, 90000), 10120)
        self.assertEqual(event_ms(10000, 480000, 485760, 48000), 10120)
        self.assertEqual(event_ms(0, 0, 3000, 90000), Fraction(100, 3))
        self.assertEqual(difference(704, 4294967000), 1000)
        self.assertEqual(difference(664, 4294967000), 960)
        self.assertEqual(difference(4294967000, 664), -960)
        with self.assertRaises(ValueError):
            difference(3, 0, False)
        with self.assertRaises(ValueError):
            difference(2**31, 0)

    def test_deadline(self):
        self.assertEqual(pair(), (10100, 10100, 50210, 50215, 50220, 50220, 0))
        self.assertEqual(pair(200)[-1], -200)
        self.assertEqual(pair(video_wait=20)[-1], 15)
        self.assertEqual(pair(delay=220)[-3:], (50320, 50320, 0))
        self.assertEqual(finish(50220, 50212, 10), (50210, 50222))
        self.assertEqual(pair(video_wait=5)[-1], 0)
        self.assertEqual(pair(video_wait=6)[-1], 1)

    def test_rate(self):
        for ppm in (-137, -100, 0, 73, 100, 500):
            for n, demand, used, level, missing, divisor in drift(ppm, 2000):
                expected = 48000*n + (48*n*ppm)//1000
                self.assertEqual(demand, expected)
                self.assertEqual(level, max(0, 5760 + 48000*n - expected))
                self.assertEqual(used + level, 5760 + 48000*n)
                self.assertEqual(missing, max(0, expected - 48000*n - 5760))
                self.assertEqual(divisor, 480000)
        self.assertEqual(list(drift(100, 600))[-1][3], 2880)
        self.assertEqual(list(drift(100, 1210))[-1][4], 48)

    def test_learn(self):
        for ppm in (-100, 0, 100):
            row = list(drift(ppm, 7200, True))[-1]
            self.assertEqual(row[3:], (5760 - 48*ppm//100, 0, 480000 + 48*ppm//100))
        for row in drift(137, 7200, True):
            self.assertLessEqual(abs(row[3] - 5760), 70)
            self.assertEqual(row[4], 0)


if __name__ == "__main__":
    unittest.main()
