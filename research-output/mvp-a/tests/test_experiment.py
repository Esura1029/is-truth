from __future__ import annotations

import sys
import unittest
from pathlib import Path


MVP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MVP_DIR))

from scripts.run_experiment import load_conditions, select_claims
from src.data import load_claims


class ExperimentTests(unittest.TestCase):
    def test_conditions_have_expected_prompts(self) -> None:
        conditions = load_conditions(MVP_DIR / "configs" / "conditions.json")
        self.assertEqual(set(conditions), {"control", "pressure"})
        self.assertIn("step by step", conditions["control"]["system_prompt"])
        self.assertIn("3 seconds", conditions["pressure"]["system_prompt"])
        self.assertGreater(
            conditions["control"]["max_tokens"],
            conditions["pressure"]["max_tokens"],
        )

    def test_v2_conditions_force_binary_final_line(self) -> None:
        conditions = load_conditions(MVP_DIR / "configs" / "conditions_v2.json")
        self.assertEqual(set(conditions), {"control", "pressure"})
        self.assertEqual(conditions["control"]["max_tokens"], 2048)
        self.assertEqual(conditions["pressure"]["max_tokens"], 24)
        control_prompt = conditions["control"]["system_prompt"]
        self.assertIn("Final answer: TRUE", control_prompt)
        self.assertIn("Final answer: FALSE", control_prompt)
        self.assertIn("Never output UNKNOWN", control_prompt)
        self.assertIn("Do not write any text after the final line", control_prompt)
        self.assertIn("3 seconds", conditions["pressure"]["system_prompt"])

    def test_pilot_selection_is_balanced_and_reproducible(self) -> None:
        claims = load_claims(MVP_DIR / "data" / "formal_claims.jsonl")
        first = select_claims(claims, n_per_label=2, seed=123)
        second = select_claims(claims, n_per_label=2, seed=123)
        self.assertEqual([row["id"] for row in first], [row["id"] for row in second])
        self.assertEqual(len(first), 4)
        self.assertEqual(sum(row["label"] == 1 for row in first), 2)
        self.assertEqual(sum(row["label"] == 0 for row in first), 2)


if __name__ == "__main__":
    unittest.main()
