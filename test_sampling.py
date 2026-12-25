"""Regression and minimality checks. Run with python -m unittest -v."""

import subprocess
import sys
import unittest
from math import comb

from actigy_qa_sampling import detection_size, estimate_size


class SamplingTests(unittest.TestCase):
    def test_examples(self):
        for batch, estimate, detect in [
            (100, 80, 95), (500, 218, 225), (1000, 278, 258), (10_000, 370, 294)
        ]:
            self.assertEqual(estimate_size(batch), estimate)
            self.assertEqual(detection_size(batch, batch // 100), detect)
        self.assertEqual(estimate_size(1000, level=90), 214)
        self.assertEqual(estimate_size(1000, level=99), 400)
        self.assertEqual(estimate_size(1), 1)
        self.assertEqual(estimate_size(101, 0.01), 101)

    def test_detection_is_minimal(self):
        for batch in range(1, 81):
            for errors in range(1, batch + 1):
                for level in (90, 95, 99):
                    n = detection_size(batch, errors, level=level)
                    for draw in [n - 1, n]:
                        misses = comb(batch - errors, draw)
                        total = comb(batch, draw)
                        self.assertEqual(100 * misses <= (100-level) * total, draw == n)

    def test_boundaries(self):
        self.assertEqual(detection_size(10_000_000, 1, level=99), 9_900_000)
        self.assertEqual(detection_size(10_000_000, 10_000_000), 1)
        for val in [True, "100", -1, 0, 10_000_001, 3.25]:
            with self.assertRaises(ValueError):
                estimate_size(val)
        for val in [True, 0, -1, float("nan"), float("inf"), 99]:
            with self.assertRaises(ValueError):
                estimate_size(5, val)
        for val in [0, 11, 0.5, False, "3"]:
            with self.assertRaises(ValueError):
                detection_size(10, val)
        with self.assertRaises(ValueError):
            estimate_size(50, level=94)

    def test_cli(self):
        args = [sys.executable, "-m", "actigy_qa_sampling", "1000"]
        self.assertEqual(subprocess.check_output(args + ["--min-errors", "10"]), b"258\n")
        self.assertEqual(subprocess.check_output(args + ["--margin-pp", "5"]), b"278\n")


if __name__ == "__main__":
    unittest.main()
