from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data import load_claims, normalize_label


class DataTests(unittest.TestCase):
    def test_normalize_binary_labels(self) -> None:
        self.assertEqual(normalize_label(1), 1)
        self.assertEqual(normalize_label(False), 0)
        self.assertEqual(normalize_label("SUPPORTS"), 1)
        self.assertEqual(normalize_label("refutes"), 0)
        self.assertIsNone(normalize_label("NOT ENOUGH INFO"))

    def test_load_claims(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "claims.jsonl"
            path.write_text(
                "\n".join(
                    [
                        json.dumps({"id": "a", "claim": "A", "label": 1}),
                        json.dumps({"claim": "B", "label": "false"}),
                    ]
                ),
                encoding="utf-8",
            )
            claims = load_claims(path)
            self.assertEqual(len(claims), 2)
            self.assertEqual(claims[0]["id"], "a")
            self.assertEqual(claims[0]["claim"], "A")
            self.assertEqual(claims[0]["label"], 1)
            self.assertEqual(claims[1]["id"], "claim-0002")
            self.assertEqual(claims[1]["label"], 0)

    def test_missing_claim_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.jsonl"
            path.write_text('{"id": "x", "label": 1}\n', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_claims(path)


if __name__ == "__main__":
    unittest.main()
