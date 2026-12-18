from __future__ import annotations

import json
import sys
import unittest
from collections import Counter
from pathlib import Path


MVP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MVP_DIR))

from src.data import load_claims


class FormalDataTests(unittest.TestCase):
    def test_formal_claims_are_balanced_and_match_sources(self) -> None:
        claims = load_claims(MVP_DIR / "data" / "formal_claims.jsonl")
        self.assertEqual(len(claims), 300)
        labels = Counter(claim["label"] for claim in claims)
        self.assertEqual(labels, {0: 150, 1: 150})
        self.assertEqual(len({claim["id"] for claim in claims}), 300)
        self.assertEqual(len({claim["claim"].casefold() for claim in claims}), 300)

    def test_formal_manifest_and_lengths(self) -> None:
        manifest = json.loads(
            (MVP_DIR / "data" / "formal_claims_manifest.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(manifest["dataset"], "FEVER")
        self.assertEqual(manifest["version"], "v1.0")
        self.assertEqual(manifest["total_selected"], 300)
        self.assertEqual(manifest["label_counts"], {"1": 150, "0": 150})
        self.assertEqual(
            manifest["exact_length_pairs"],
            {"characters": True, "words": True},
        )

        with (MVP_DIR / "data" / "formal_claims.jsonl").open(
            "r", encoding="utf-8"
        ) as handle:
            rows = [json.loads(line) for line in handle if line.strip()]
        for row in rows:
            self.assertEqual(row["source"], "FEVER")
            self.assertEqual(row["source_split"], "train")
            self.assertEqual(row["length_chars"], len(row["claim"]))
            self.assertEqual(row["length_words"], len(row["claim"].split()))

        true_rows = [row for row in rows if row["label"] == 1]
        false_rows = [row for row in rows if row["label"] == 0]
        self.assertEqual(
            sorted(row["length_chars"] for row in true_rows),
            sorted(row["length_chars"] for row in false_rows),
        )
        self.assertEqual(
            sorted(row["length_words"] for row in true_rows),
            sorted(row["length_words"] for row in false_rows),
        )


if __name__ == "__main__":
    unittest.main()
