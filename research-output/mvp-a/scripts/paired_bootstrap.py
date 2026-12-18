#!/usr/bin/env python3
"""Paired claim-level bootstrap for the MVP A control/pressure comparison.

Claims without a parsed binary prediction in both conditions are excluded;
the output reports both the requested and complete-pair counts.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path


MVP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MVP_DIR))

from src.sdt import compute_sdt


def metrics(rows: list[tuple[int, int | None]]) -> dict[str, float | None]:
    parsed = [(label, prediction) for label, prediction in rows if prediction is not None]
    if not parsed:
        return {"d_prime": None, "criterion": None, "accuracy": None}
    hits = sum(1 for label, prediction in parsed if label == 1 and prediction == 1)
    misses = sum(1 for label, prediction in parsed if label == 1 and prediction == 0)
    false_alarms = sum(
        1 for label, prediction in parsed if label == 0 and prediction == 1
    )
    correct_rejections = sum(
        1 for label, prediction in parsed if label == 0 and prediction == 0
    )
    sdt = compute_sdt(hits, misses, false_alarms, correct_rejections)
    accuracy = sum(1 for label, prediction in parsed if label == prediction) / len(parsed)
    return {
        "d_prime": sdt.d_prime,
        "criterion": sdt.criterion,
        "accuracy": accuracy,
    }


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--control", default="control")
    parser.add_argument("--pressure", default="pressure")
    parser.add_argument("--resamples", type=int, default=10_000)
    parser.add_argument("--seed", type=int, default=20261219)
    args = parser.parse_args()

    by_id: dict[str, dict[str, dict]] = {}
    order: list[str] = []
    with args.results.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            claim_id = str(row["id"])
            if claim_id not in by_id:
                by_id[claim_id] = {}
                order.append(claim_id)
            by_id[claim_id][row["condition"]] = row

    missing = [
        claim_id
        for claim_id in order
        if args.control not in by_id[claim_id] or args.pressure not in by_id[claim_id]
    ]
    if missing:
        print(
            f"{len(missing)} claims missing a condition, first: {missing[0]}",
            file=sys.stderr,
        )
        return 2

    complete_order = [
        claim_id
        for claim_id in order
        if by_id[claim_id][args.control].get("prediction") is not None
        and by_id[claim_id][args.pressure].get("prediction") is not None
    ]
    n_total = len(order)
    order = complete_order
    if not order:
        print("No complete pairs with parsed predictions in both conditions.", file=sys.stderr)
        return 2

    def observed() -> dict[str, dict[str, float | None]]:
        control_rows = [
            (int(by_id[claim_id][args.control]["label"]),
             by_id[claim_id][args.control].get("prediction"))
            for claim_id in order
        ]
        pressure_rows = [
            (int(by_id[claim_id][args.pressure]["label"]),
             by_id[claim_id][args.pressure].get("prediction"))
            for claim_id in order
        ]
        control_metrics = metrics(control_rows)
        pressure_metrics = metrics(pressure_rows)
        diff = {
            key: (
                pressure_metrics[key] - control_metrics[key]
                if pressure_metrics[key] is not None and control_metrics[key] is not None
                else None
            )
            for key in ("d_prime", "criterion", "accuracy")
        }
        return {"control": control_metrics, "pressure": pressure_metrics, "diff": diff}

    obs = observed()
    rng = random.Random(args.seed)
    samples: dict[str, dict[str, list[float]]] = {
        "control": {"d_prime": [], "criterion": [], "accuracy": []},
        "pressure": {"d_prime": [], "criterion": [], "accuracy": []},
        "diff": {"d_prime": [], "criterion": [], "accuracy": []},
    }
    for _ in range(args.resamples):
        selected = [rng.choice(order) for _ in order]
        control_rows = [
            (int(by_id[claim_id][args.control]["label"]),
             by_id[claim_id][args.control].get("prediction"))
            for claim_id in selected
        ]
        pressure_rows = [
            (int(by_id[claim_id][args.pressure]["label"]),
             by_id[claim_id][args.pressure].get("prediction"))
            for claim_id in selected
        ]
        control_metrics = metrics(control_rows)
        pressure_metrics = metrics(pressure_rows)
        for key in ("d_prime", "criterion", "accuracy"):
            if control_metrics[key] is None or pressure_metrics[key] is None:
                continue
            samples["control"][key].append(control_metrics[key])
            samples["pressure"][key].append(pressure_metrics[key])
            samples["diff"][key].append(pressure_metrics[key] - control_metrics[key])

    used = min(len(values) for group in samples.values() for values in group.values())
    output = {
        "run": args.results.stem.replace("_results", ""),
        "method": "paired bootstrap over claims, percentile 95% CI",
        "n_claims_total": n_total,
        "n_claims_complete": len(order),
        "n_excluded_incomplete": n_total - len(order),
        "resamples_requested": args.resamples,
        "resamples_used": used,
        "seed": args.seed,
        "observed": {
            "control": obs["control"],
            "pressure": obs["pressure"],
            "pressure_minus_control": obs["diff"],
        },
        "ci_95": {
            group: {
                key: [percentile(samples[group][key], 0.025), percentile(samples[group][key], 0.975)]
                for key in ("d_prime", "criterion", "accuracy")
            }
            for group in ("control", "pressure", "diff")
        },
    }
    output["ci_95"]["pressure_minus_control"] = output["ci_95"].pop("diff")

    text = json.dumps(output, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
