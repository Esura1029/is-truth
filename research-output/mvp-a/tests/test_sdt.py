from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.sdt import compute_sdt, compute_sdt_from_rows


class SDTTests(unittest.TestCase):
    def test_symmetric_rates(self) -> None:
        result = compute_sdt(hits=7, misses=3, false_alarms=3, correct_rejections=7)
        self.assertAlmostEqual(result.hit_rate, 0.7)
        self.assertAlmostEqual(result.false_alarm_rate, 0.3)
        self.assertAlmostEqual(result.d_prime, 1.0488, places=3)
        self.assertAlmostEqual(result.criterion, 0.0, places=6)

    def test_equal_rates_show_bias(self) -> None:
        result = compute_sdt(hits=7, misses=3, false_alarms=7, correct_rejections=3)
        self.assertAlmostEqual(result.d_prime, 0.0, places=6)
        self.assertAlmostEqual(result.criterion, -0.5244, places=3)

    def test_extreme_rates_are_finite(self) -> None:
        result = compute_sdt(hits=10, misses=0, false_alarms=0, correct_rejections=10)
        self.assertTrue(math.isfinite(result.d_prime))
        self.assertTrue(math.isfinite(result.criterion))

    def test_compute_from_rows(self) -> None:
        result = compute_sdt_from_rows([(1, 1), (1, 0), (0, 1), (0, 0), (1, None)])
        self.assertEqual(result.hits, 1)
        self.assertEqual(result.misses, 1)
        self.assertEqual(result.false_alarms, 1)
        self.assertEqual(result.correct_rejections, 1)
        self.assertAlmostEqual(result.d_prime, 0.0, places=6)

    def test_missing_class_raises(self) -> None:
        with self.assertRaises(ValueError):
            compute_sdt(hits=0, misses=0, false_alarms=0, correct_rejections=10)


if __name__ == "__main__":
    unittest.main()
