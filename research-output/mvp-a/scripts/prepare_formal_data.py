#!/usr/bin/env python3
"""Build the 300-claim MVP A dataset from the public FEVER v1.0 train split.

The script downloads FEVER's train.jsonl only if it is not already cached. It
filters to the binary labels SUPPORTS/REFUTES, deduplicates claims, samples 150
true and 150 false claims, and length-matches each true claim to the nearest
remaining false claim by character length (word length and source id break
ties).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import shutil
import statistics
import sys
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


MVP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MVP_DIR))

from src.data import normalize_label


FEVER_TRAIN_URL = "https://fever.ai/download/fever/train.jsonl"
DEFAULT_SOURCE = MVP_DIR / "data" / "raw" / "fever_train.jsonl"
DEFAULT_OUTPUT = MVP_DIR / "data" / "formal_claims.jsonl"
DEFAULT_MANIFEST = MVP_DIR / "data" / "formal_claims_manifest.json"


def download_file(url: str, path: Path) -> None:
    """Download a source file atomically into the local cache."""
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(path.suffix + ".part")
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "IsTruth-MVP-A/1.0 (research dataset preparation)"},
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        with partial.open("wb") as handle:
            shutil.copyfileobj(response, handle, length=1024 * 1024)
    partial.replace(path)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def portable_path(path: Path) -> str:
    """Return a repository-relative path when possible, for a portable manifest."""
    try:
        return path.resolve().relative_to(MVP_DIR.resolve()).as_posix()
    except ValueError:
        return str(path)


def load_fever(path: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Read FEVER train.jsonl, keeping only binary SUPPORTS/REFUTES claims."""
    records: list[dict[str, Any]] = []
    raw_labels: Counter[str] = Counter()
    seen_claims: set[str] = set()
    duplicate_count = 0

    with path.open("r", encoding="utf-8") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            line = raw_line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(item, dict):
                raise ValueError(f"{path}:{line_number}: expected a JSON object")

            raw_label = item.get("label")
            raw_labels[str(raw_label)] += 1
            label = normalize_label(raw_label)
            if label is None:
                continue
            claim = " ".join(str(item.get("claim") or "").split())
            if not claim:
                continue
            key = claim.casefold()
            if key in seen_claims:
                duplicate_count += 1
                continue
            seen_claims.add(key)
            source_id = str(item.get("id") or f"row-{line_number}")
            records.append(
                {
                    "source_id": source_id,
                    "claim": claim,
                    "label": label,
                    "length_chars": len(claim),
                    "length_words": len(claim.split()),
                }
            )

    metadata = {
        "raw_label_counts": dict(sorted(raw_labels.items())),
        "duplicate_claims_skipped": duplicate_count,
        "binary_claims_available": len(records),
        "binary_true_available": sum(1 for row in records if row["label"] == 1),
        "binary_false_available": sum(1 for row in records if row["label"] == 0),
    }
    return records, metadata


def describe(values: list[int | float]) -> dict[str, Any]:
    values = [float(value) for value in values]
    if not values:
        return {"n": 0}
    return {
        "n": len(values),
        "mean": round(statistics.mean(values), 3),
        "median": round(statistics.median(values), 3),
        "sd": round(statistics.stdev(values), 3) if len(values) > 1 else 0.0,
        "min": round(min(values), 3),
        "max": round(max(values), 3),
    }


def select_matched(
    true_rows: list[dict[str, Any]],
    false_rows: list[dict[str, Any]],
    *,
    n_per_label: int,
    seed: int,
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """Sample true claims and greedily pair each with a nearest-length false claim."""
    if len(true_rows) < n_per_label or len(false_rows) < n_per_label:
        raise ValueError(
            "Not enough binary claims: "
            f"true={len(true_rows)}, false={len(false_rows)}, need={n_per_label}"
        )

    rng = random.Random(seed)
    true_sample = rng.sample(true_rows, n_per_label)
    false_pool = list(false_rows)
    pairs: list[tuple[dict[str, Any], dict[str, Any]]] = []

    for target in true_sample:
        best_index = min(
            range(len(false_pool)),
            key=lambda index: (
                abs(false_pool[index]["length_chars"] - target["length_chars"]),
                abs(false_pool[index]["length_words"] - target["length_words"]),
                false_pool[index]["source_id"],
            ),
        )
        false_match = false_pool.pop(best_index)
        pairs.append((target, false_match))

    rng.shuffle(pairs)
    return pairs


def build(
    source: Path,
    *,
    n_per_label: int,
    seed: int,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    records, metadata = load_fever(source)
    true_rows = [row for row in records if row["label"] == 1]
    false_rows = [row for row in records if row["label"] == 0]
    pairs = select_matched(
        true_rows,
        false_rows,
        n_per_label=n_per_label,
        seed=seed,
    )

    output_rows: list[dict[str, Any]] = []
    for index, (true_row, false_row) in enumerate(pairs, start=1):
        for row in (true_row, false_row):
            output_rows.append(
                {
                    "id": f"fever-{row['source_id']}",
                    "claim": row["claim"],
                    "label": row["label"],
                    "source": "FEVER",
                    "source_split": "train",
                    "source_id": row["source_id"],
                    "length_chars": row["length_chars"],
                    "length_words": row["length_words"],
                }
            )

    true_selected = [row for row in output_rows if row["label"] == 1]
    false_selected = [row for row in output_rows if row["label"] == 0]
    char_diffs = [
        abs(true_row["length_chars"] - false_row["length_chars"])
        for true_row, false_row in pairs
    ]
    word_diffs = [
        abs(true_row["length_words"] - false_row["length_words"])
        for true_row, false_row in pairs
    ]
    manifest = {
        "dataset": "FEVER",
        "version": "v1.0",
        "source_url": FEVER_TRAIN_URL,
        "source_split": "train",
        "source_file": portable_path(source),
        "source_bytes": source.stat().st_size,
        "source_sha256": sha256_file(source),
        "license": (
            "CC BY-SA 3.0 (FEVER dataset card; annotations incorporate "
            "Wikipedia material under the applicable Wikipedia license terms)"
        ),
        "citation": (
            "Thorne, Vlachos, Christodoulopoulos, and Mittal (2018), "
            "FEVER: a Large-scale Dataset for Fact Extraction and VERification"
        ),
        "created_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "seed": seed,
        "n_per_label": n_per_label,
        "total_selected": len(output_rows),
        "label_counts": dict(Counter(str(row["label"]) for row in output_rows)),
        "raw": metadata,
        "matching": (
            "150 SUPPORTS claims sampled uniformly without replacement; each "
            "matched to the nearest remaining REFUTES claim by character "
            "length, then word length and source id."
        ),
        "exact_length_pairs": {
            "characters": all(diff == 0 for diff in char_diffs),
            "words": all(diff == 0 for diff in word_diffs),
        },
        "length_chars": {
            "true": describe([row["length_chars"] for row in true_selected]),
            "false": describe([row["length_chars"] for row in false_selected]),
            "paired_abs_diff": describe(char_diffs),
        },
        "length_words": {
            "true": describe([row["length_words"] for row in true_selected]),
            "false": describe([row["length_words"] for row in false_selected]),
            "paired_abs_diff": describe(word_diffs),
        },
    }
    return output_rows, manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--n-per-label", type=int, default=150)
    parser.add_argument("--seed", type=int, default=20261218)
    parser.add_argument(
        "--force-download",
        action="store_true",
        help="download FEVER train.jsonl even if the cached file exists",
    )
    args = parser.parse_args()

    if args.n_per_label <= 0:
        parser.error("--n-per-label must be positive")
    source = args.source.expanduser()
    if args.force_download or not source.exists():
        print(f"Downloading {FEVER_TRAIN_URL} -> {source}")
        download_file(FEVER_TRAIN_URL, source)

    try:
        rows, manifest = build(source, n_per_label=args.n_per_label, seed=args.seed)
    except Exception as exc:
        print(f"Could not build formal dataset: {exc}", file=sys.stderr)
        return 2

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"output={args.output} n={len(rows)}")
    print(f"manifest={args.manifest}")
    print(
        "char lengths: "
        f"true={manifest['length_chars']['true']['mean']}, "
        f"false={manifest['length_chars']['false']['mean']}, "
        f"mean_abs_pair_diff={manifest['length_chars']['paired_abs_diff']['mean']}, "
        f"max_pair_diff={manifest['length_chars']['paired_abs_diff']['max']}"
    )
    print(
        "word lengths: "
        f"true={manifest['length_words']['true']['mean']}, "
        f"false={manifest['length_words']['false']['mean']}, "
        f"mean_abs_pair_diff={manifest['length_words']['paired_abs_diff']['mean']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
