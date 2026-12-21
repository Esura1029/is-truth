from __future__ import annotations

import json
import sys
import unittest
from collections import Counter
from pathlib import Path


PILOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PILOT_DIR))

DATA_FILE = PILOT_DIR / "data" / "memory_items.jsonl"
VIGNETTES_FILE = PILOT_DIR / "configs" / "vignettes_memory.json"


def load_items():
    with DATA_FILE.open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


class MemoryItemsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = load_items()
        cls.main = [item for item in cls.items if item["split"] == "main"]
        cls.practice = [item for item in cls.items if item["split"] == "practice"]

    def test_counts(self):
        self.assertEqual(len(self.main), 40)
        self.assertEqual(len(self.practice), 4)
        self.assertEqual(sum(len(item["questions"]) for item in self.main), 80)
        self.assertEqual(
            sorted(Counter(item["category"] for item in self.main).values()),
            [4] * 10,
        )

    def test_each_item_has_two_questions_and_three_unique_options(self):
        for item in self.items:
            self.assertEqual(len(item["questions"]), 2, item["id"])
            for question in item["questions"]:
                self.assertEqual(len(question["options"]), 3, item["id"])
                letters = [option["letter"] for option in question["options"]]
                self.assertEqual(letters, ["A", "B", "C"], item["id"])
                texts = [option["text"] for option in question["options"]]
                self.assertEqual(len(set(texts)), 3, item["id"])
                self.assertEqual(
                    set(texts),
                    {
                        question["original"],
                        question["misleading"],
                        question["unsure"],
                    },
                    item["id"],
                )

    def test_original_and_misleading_are_separated(self):
        for item in self.items:
            for question in item["questions"]:
                self.assertIn(question["original"], item["article"], item["id"])
                self.assertNotIn(question["original"], item["misleading_note"], item["id"])
                self.assertIn(
                    question["misleading"], item["misleading_note"], item["id"]
                )
                self.assertNotIn(
                    question["misleading"], item["article"], item["id"]
                )
                self.assertEqual(question["unsure"], "Not sure")
                self.assertNotIn(question["unsure"], item["article"])
                self.assertNotIn(question["unsure"], item["misleading_note"])

    def test_vignettes_are_matched_in_word_count(self):
        vignettes = json.loads(VIGNETTES_FILE.read_text(encoding="utf-8"))
        self.assertEqual(set(vignettes), {"neutral", "stress"})
        counts = {name: len(v["text"].split()) for name, v in vignettes.items()}
        self.assertEqual(counts["neutral"], 31)
        self.assertEqual(counts["stress"], 31)
        self.assertEqual(vignettes["neutral"]["word_count"], 31)
        self.assertEqual(vignettes["stress"]["word_count"], 31)


if __name__ == "__main__":
    unittest.main()
