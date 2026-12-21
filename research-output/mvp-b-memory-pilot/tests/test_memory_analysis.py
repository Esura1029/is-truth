from __future__ import annotations

import sys
import unittest
from pathlib import Path


PILOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PILOT_DIR))
sys.path.insert(0, str(PILOT_DIR / "scripts"))

import analyze_memory_probe as analysis  # noqa: E402


def make_row(item_id, condition, outcomes):
    return {
        "run_name": "synthetic",
        "model_path": "synthetic/model.gguf",
        "condition": condition,
        "item_id": item_id,
        "category": "council",
        "split": "main",
        "question_results": [
            {"index": index, "outcome": outcome}
            for index, outcome in enumerate(outcomes, start=1)
        ],
    }


class MemoryAnalysisTest(unittest.TestCase):
    def setUp(self):
        self.rows = []
        self.rows.append(make_row("item1", "neutral", ["original", "original"]))
        self.rows.append(make_row("item2", "neutral", ["misleading", "unsure"]))
        self.rows.append(
            make_row("item1", "stress_post", ["misleading", "original"])
        )
        self.rows.append(
            make_row("item2", "stress_post", ["misleading", "unsure"])
        )

    def test_condition_metrics(self):
        metrics = analysis._condition_metrics(self.rows)
        neutral = metrics["by_condition"]["neutral"]
        self.assertEqual(neutral["n_parsed"], 4)
        self.assertEqual(neutral["n_total"], 4)
        self.assertAlmostEqual(neutral["adoption"], 0.25)
        self.assertAlmostEqual(neutral["correct"], 0.5)
        self.assertAlmostEqual(neutral["unsure"], 0.25)
        self.assertEqual(neutral["n_items"], 2)

    def test_contrast_observed_deltas(self):
        contrast = analysis._contrast(
            self.rows, "stress_post", "neutral", resamples=200, seed=20261221
        )
        self.assertEqual(contrast["n_complete_questions"], 4)
        self.assertEqual(contrast["n_complete_items"], 2)
        deltas = contrast["observed_deltas_a_minus_b"]
        self.assertAlmostEqual(deltas["adoption"], 0.25)
        self.assertAlmostEqual(deltas["correct"], -0.25)
        self.assertAlmostEqual(deltas["unsure"], 0.0)
        for metric in ("adoption", "correct", "unsure"):
            low, high = contrast["ci_95"][metric]
            self.assertLessEqual(low, high)

    def test_contrast_skips_unparsed_questions(self):
        rows = self.rows + [
            make_row("item3", "neutral", ["original", None]),
            make_row("item3", "stress_post", [None, "misleading"]),
        ]
        contrast = analysis._contrast(
            rows, "stress_post", "neutral", resamples=100, seed=1
        )
        self.assertEqual(contrast["n_complete_questions"], 4)


if __name__ == "__main__":
    unittest.main()
