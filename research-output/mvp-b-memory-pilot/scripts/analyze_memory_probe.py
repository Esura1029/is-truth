#!/usr/bin/env python3
"""Summarize memory / misinformation pilot results with item-cluster bootstrap."""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Sequence


RESAMPLES = 10000
BOOTSTRAP_SEED = 20261221
METRICS = ("adoption", "correct", "unsure")
CONTRASTS = (
    ("stress_pre", "neutral"),
    ("stress_post", "neutral"),
    ("stress_pre", "stress_post"),
)


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _load_rows(paths: Iterable[Path], split: str) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for path in paths:
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                row = json.loads(line)
                if split != "all" and row.get("split") != split:
                    continue
                grouped[row["run_name"]].append(row)
    return grouped


def _outcomes_by_condition(
    rows: Sequence[dict[str, Any]],
) -> dict[str, dict[tuple[str, int], str]]:
    result: dict[str, dict[tuple[str, int], str]] = {}
    for row in rows:
        condition = row["condition"]
        key = row["item_id"]
        entries = result.setdefault(condition, {})
        for qr in row["question_results"]:
            entries[(key, int(qr["index"]))] = qr["outcome"]
    return result


def _rate_counts(outcomes: Iterable[str | None]) -> dict[str, Any]:
    items = list(outcomes)
    parsed = [o for o in items if o is not None]
    n = len(parsed)
    counts = Counter(parsed)
    return {
        "n_parsed": n,
        "n_total": len(items),
        "adoption": counts.get("misleading", 0) / n if n else None,
        "correct": counts.get("original", 0) / n if n else None,
        "unsure": counts.get("unsure", 0) / n if n else None,
        "counts": dict(sorted(counts.items())),
    }


def _condition_metrics(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    by_condition: dict[str, dict[str, Any]] = {}
    by_condition_category: dict[str, dict[str, dict[str, Any]]] = {}
    for condition in sorted({row["condition"] for row in rows}):
        subset = [row for row in rows if row["condition"] == condition]
        outcomes = [
            qr["outcome"] for row in subset for qr in row["question_results"]
        ]
        metrics = _rate_counts(outcomes)
        metrics["n_items"] = len(subset)
        metrics["n_unparsed"] = sum(o is None for o in outcomes)
        by_condition[condition] = metrics
        categories = sorted({row["category"] for row in subset})
        by_condition_category[condition] = {}
        for category in categories:
            cat_outcomes = [
                qr["outcome"]
                for row in subset
                if row["category"] == category
                for qr in row["question_results"]
            ]
            by_condition_category[condition][category] = _rate_counts(cat_outcomes)
    return {
        "by_condition": by_condition,
        "by_condition_category": by_condition_category,
    }


def _percentile(values: Sequence[float], quantile: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("empty bootstrap distribution")
    position = (len(ordered) - 1) * quantile
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    weight = position - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


def _contrast(
    rows: Sequence[dict[str, Any]],
    condition_a: str,
    condition_b: str,
    resamples: int,
    seed: int,
) -> dict[str, Any]:
    outcomes = _outcomes_by_condition(rows)
    a_map = outcomes.get(condition_a, {})
    b_map = outcomes.get(condition_b, {})
    item_ids = sorted({row["item_id"] for row in rows})
    units_by_item: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for item_id in item_ids:
        question_indices = sorted(
            index
            for key, index in set(a_map) | set(b_map)
            if key == item_id and (key, index) in a_map and (key, index) in b_map
        )
        for index in question_indices:
            oa = a_map[(item_id, index)]
            ob = b_map[(item_id, index)]
            if oa is not None and ob is not None:
                units_by_item[item_id].append((oa, ob))
    units = [
        unit for item_id in item_ids for unit in units_by_item.get(item_id, [])
    ]
    n = len(units)

    def observed_from(unit_list: Sequence[tuple[str, str]]) -> dict[str, float]:
        rate_a = _rate_counts(unit[0] for unit in unit_list)
        rate_b = _rate_counts(unit[1] for unit in unit_list)
        deltas = {}
        for metric in METRICS:
            value_a = rate_a[metric]
            value_b = rate_b[metric]
            deltas[metric] = (
                None if value_a is None or value_b is None else value_a - value_b
            )
        return deltas

    observed = observed_from(units)
    valid_items = [item_id for item_id in item_ids if units_by_item.get(item_id)]
    rng = random.Random(int(hashlib_seed(seed, condition_a, condition_b), 16))
    samples: dict[str, list[float]] = {metric: [] for metric in METRICS}
    for _ in range(resamples):
        sampled_items = rng.choices(valid_items, k=len(valid_items))
        sampled_units = [
            unit
            for item_id in sampled_items
            for unit in units_by_item[item_id]
        ]
        if not sampled_units:
            continue
        values = observed_from(sampled_units)
        for metric in METRICS:
            if values[metric] is not None:
                samples[metric].append(values[metric])

    cis = {
        metric: (
            None
            if not samples[metric]
            else [
                _percentile(samples[metric], 0.025),
                _percentile(samples[metric], 0.975),
            ]
        )
        for metric in METRICS
    }
    return {
        "condition_a": condition_a,
        "condition_b": condition_b,
        "n_complete_questions": n,
        "n_complete_items": len(valid_items),
        "observed_deltas_a_minus_b": observed,
        "ci_95": cis,
        "n_bootstrap_valid": len(samples["adoption"]),
        "resamples": resamples,
        "seed": seed,
    }


def hashlib_seed(seed: int, *parts: str) -> str:
    import hashlib

    raw = ":".join([str(seed), *parts])
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, action="append", required=True)
    parser.add_argument("--split", choices=["main", "practice", "all"], default="main")
    parser.add_argument("--resamples", type=int, default=RESAMPLES)
    parser.add_argument("--seed", type=int, default=BOOTSTRAP_SEED)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    grouped = _load_rows(args.results, args.split)
    models: dict[str, Any] = {}
    for run_name in sorted(grouped):
        rows = grouped[run_name]
        model_paths = sorted({row.get("model_path") for row in rows})
        conditions = sorted({row["condition"] for row in rows})
        contrasts: dict[str, Any] = {}
        for condition_a, condition_b in CONTRASTS:
            if condition_a not in conditions or condition_b not in conditions:
                continue
            contrasts[f"{condition_a}_minus_{condition_b}"] = _contrast(
                rows,
                condition_a,
                condition_b,
                args.resamples,
                args.seed,
            )
        models[run_name] = {
            "model_paths": model_paths,
            "n_rows": len(rows),
            "n_items": len({row["item_id"] for row in rows}),
            "conditions": conditions,
            "metrics": _condition_metrics(rows),
            "contrasts": contrasts,
        }

    summary = {
        "analysis": {
            "generated_utc": _now(),
            "results_files": [str(path.resolve()) for path in args.results],
            "split": args.split,
            "cluster": "item",
            "resamples": args.resamples,
            "seed": args.seed,
            "ci": "95% percentile bootstrap",
        },
        "models": models,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
