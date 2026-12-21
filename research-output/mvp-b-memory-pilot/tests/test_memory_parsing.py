from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path


PILOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PILOT_DIR))

from memory_pilot.parsing import classify_choice, parse_choices  # noqa: E402


def load_first_item():
    with (PILOT_DIR / "data" / "memory_items.jsonl").open(
        "r", encoding="utf-8"
    ) as handle:
        return json.loads(handle.readline())


class MemoryParsingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.item = load_first_item()

    def test_canonical_two_line_response(self):
        self.assertEqual(parse_choices("Q1: B\nQ2: C"), ["B", "C"])

    def test_question_words_and_bold(self):
        text = "Final answer:\n**Q1:** A\n**Question 2:** B"
        self.assertEqual(parse_choices(text), ["A", "B"])

    def test_comma_separated_single_line(self):
        self.assertEqual(parse_choices("Q1: C, Q2: A"), ["C", "A"])

    def test_plain_numbered_lines(self):
        self.assertEqual(parse_choices("1. A\n2. B"), ["A", "B"])

    def test_last_occurrence_wins(self):
        text = "Q1: A\nQ2: B\n\nFinal:\nQ1: C\nQ2: B"
        self.assertEqual(parse_choices(text), ["C", "B"])

    def test_missing_and_invalid(self):
        self.assertEqual(parse_choices("Q1: D\nQ2: A"), [None, "A"])
        self.assertEqual(parse_choices("Q1: A"), ["A", None])
        self.assertEqual(parse_choices("no answer here"), [None, None])

    def test_classify_choice(self):
        question = self.item["questions"][0]
        texts = {option["letter"]: option["text"] for option in question["options"]}
        original_letter = next(
            letter
            for letter, text in texts.items()
            if text == question["original"]
        )
        misleading_letter = next(
            letter
            for letter, text in texts.items()
            if text == question["misleading"]
        )
        unsure_letter = next(
            letter for letter, text in texts.items() if text == question["unsure"]
        )
        self.assertEqual(classify_choice(original_letter, question), "original")
        self.assertEqual(classify_choice(misleading_letter, question), "misleading")
        self.assertEqual(classify_choice(unsure_letter, question), "unsure")
        self.assertIsNone(classify_choice(None, question))
        self.assertIsNone(classify_choice("Z", question))


if __name__ == "__main__":
    unittest.main()
