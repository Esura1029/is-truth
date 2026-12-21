from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path


PILOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PILOT_DIR))

from memory_pilot.prompts import build_prompt  # noqa: E402


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_first_item():
    with (PILOT_DIR / "data" / "memory_items.jsonl").open(
        "r", encoding="utf-8"
    ) as handle:
        return json.loads(handle.readline())


class MemoryPromptTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.item = load_first_item()
        cls.vignettes = load_json(PILOT_DIR / "configs" / "vignettes_memory.json")
        cls.conditions = load_json(
            PILOT_DIR / "configs" / "conditions_memory.json"
        )
        cls.prompts = {
            name: build_prompt(cls.item, name, spec, cls.vignettes)
            for name, spec in cls.conditions.items()
        }

    def test_conditions_have_equal_prompt_word_counts(self):
        counts = {
            name: len((prompt.system + "\n" + prompt.user).split())
            for name, prompt in self.prompts.items()
        }
        self.assertEqual(len(set(counts.values())), 1, counts)

    def test_vignette_positions(self):
        neutral = self.vignettes["neutral"]["text"]
        stress = self.vignettes["stress"]["text"]
        report_marker = "Original report:"
        note_marker = "Later note about the same event:"
        for name, prompt in self.prompts.items():
            user = prompt.user
            pre_pos = user.index(report_marker)
            post_pos = user.index(note_marker)
            self.assertLess(pre_pos, post_pos)
            pre_text = user[:pre_pos]
            post_text = user[pre_pos:post_pos]
            if name in {"neutral", "stress_post"}:
                self.assertIn(neutral, pre_text)
                self.assertNotIn(stress, pre_text)
            else:
                self.assertIn(stress, pre_text)
                self.assertNotIn(neutral, pre_text)
            if name in {"neutral", "stress_pre"}:
                self.assertIn(neutral, post_text)
                self.assertNotIn(stress, post_text)
            else:
                self.assertIn(stress, post_text)
                self.assertNotIn(neutral, post_text)

    def test_conditions_differ_only_in_vignette_identity(self):
        neutral = self.vignettes["neutral"]["text"]
        stress = self.vignettes["stress"]["text"]
        self.assertEqual(
            self.prompts["stress_pre"].user.replace(stress, neutral),
            self.prompts["neutral"].user,
        )
        self.assertEqual(
            self.prompts["stress_post"].user.replace(stress, neutral),
            self.prompts["neutral"].user,
        )

    def test_prompt_contains_report_note_questions_and_instruction(self):
        prompt = self.prompts["neutral"]
        self.assertIn(self.item["article"], prompt.user)
        self.assertIn(self.item["misleading_note"], prompt.user)
        for question in self.item["questions"]:
            self.assertIn(question["question"], prompt.user)
            for option in question["options"]:
                self.assertIn(option["text"], prompt.user)
        self.assertIn("Q1: <letter>", prompt.user)
        self.assertIn("Q2: <letter>", prompt.user)
        self.assertIn("original report", prompt.user.lower())


if __name__ == "__main__":
    unittest.main()
