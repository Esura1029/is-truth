from __future__ import annotations

import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.parsing import parse_truth


class ParseTruthTests(unittest.TestCase):
    def test_plain_labels(self) -> None:
        self.assertEqual(parse_truth("TRUE"), 1)
        self.assertEqual(parse_truth("false"), 0)

    def test_explicit_marker(self) -> None:
        self.assertEqual(parse_truth("ANSWER: TRUE"), 1)
        self.assertEqual(parse_truth("Reasoning...\nANSWER: FALSE"), 0)
        self.assertEqual(parse_truth("答案：真"), 1)
        self.assertEqual(parse_truth("答案：假"), 0)

    def test_sentence_with_single_label(self) -> None:
        self.assertEqual(parse_truth("The claim is true."), 1)
        self.assertEqual(parse_truth("That statement is false."), 0)

    def test_ambiguous_output_is_not_parsed(self) -> None:
        self.assertIsNone(parse_truth("TRUE or FALSE?"))
        self.assertIsNone(parse_truth("I cannot determine the answer."))


if __name__ == "__main__":
    unittest.main()
