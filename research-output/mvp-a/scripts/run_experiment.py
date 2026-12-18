#!/usr/bin/env python3
"""Run MVP A truth judgments under the configured prompt conditions."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import sys
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


MVP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MVP_DIR))

from src.config import Config
from src.data import load_claims
from src.llm_client import ChatClient, LLMError
from src.parsing import parse_truth
from src.sdt import compute_sdt_from_rows


DEFAULT_CONDITIONS = MVP_DIR / "configs" / "conditions.json"
DEFAULT_OUTPUT_DIR = MVP_DIR / "results"


def load_conditions(path: Path) -> dict[str, dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not data:
        raise ValueError("conditions file must be a non-empty JSON object")
    conditions: dict[str, dict[str, Any]] = {}
    for name, value in data.items():
        if not isinstance(value, dict):
            raise ValueError(f"condition {name!r} must be an object")
        prompt = value.get("system_prompt")
        max_tokens = value.get("max_tokens")
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError(f"condition {name!r} needs a non-empty system_prompt")
        if not isinstance(max_tokens, int) or max_tokens <= 0:
            raise ValueError(f"condition {name!r} needs positive integer max_tokens")
        conditions[name] = {
            "description": str(value.get("description") or ""),
            "system_prompt": prompt,
            "max_tokens": max_tokens,
        }
    return conditions


def select_claims(
    claims: list[dict[str, Any]],
    *,
    n_per_label: int | None,
    seed: int,
) -> list[dict[str, Any]]:
    if n_per_label is None:
        return list(claims)
    rng = random.Random(seed)
    by_label: dict[int, list[dict[str, Any]]] = {0: [], 1: []}
    for claim in claims:
        by_label[int(claim["label"])].append(claim)
    for label, rows in by_label.items():
        if len(rows) < n_per_label:
            raise ValueError(
                f"not enough claims for label {label}: {len(rows)} < {n_per_label}"
            )
    selected = rng.sample(by_label[1], n_per_label) + rng.sample(
        by_label[0], n_per_label
    )
    rng.shuffle(selected)
    return selected


def mean_or_none(values: list[float]) -> float | None:
    return round(statistics.mean(values), 4) if values else None


def completion_tokens(result: dict[str, Any]) -> int | None:
    usage = result.get("usage") or {}
    value = usage.get("completion_tokens")
    return int(value) if isinstance(value, (int, float)) else None


def summarize_conditions(
    results: list[dict[str, Any]],
    conditions: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    summary: dict[str, Any] = {}
    for name in conditions:
        rows = [row for row in results if row["condition"] == name]
        parsed = [
            (int(row["label"]), int(row["prediction"]))
            for row in rows
            if row.get("prediction") is not None
        ]
        unparsed = sum(1 for row in rows if row.get("prediction") is None)
        accuracy = (
            sum(1 for label, prediction in parsed if label == prediction) / len(parsed)
            if parsed
            else None
        )
        sdt = None
        sdt_error = None
        if parsed:
            try:
                sdt = asdict(compute_sdt_from_rows(parsed))
            except ValueError as exc:
                sdt_error = str(exc)
        tokens = [
            token
            for row in rows
            if (token := completion_tokens(row)) is not None
        ]
        summary[name] = {
            "n": len(rows),
            "parsed": len(parsed),
            "unparsed": unparsed,
            "accuracy": accuracy,
            "d_prime": sdt["d_prime"] if sdt else None,
            "criterion": sdt["criterion"] if sdt else None,
            "sdt_error": sdt_error,
            "mean_completion_tokens": mean_or_none([float(value) for value in tokens]),
            "mean_elapsed_seconds": mean_or_none(
                [float(row["elapsed_seconds"]) for row in rows]
            ),
            "mean_response_chars": mean_or_none(
                [float(row["response_chars"]) for row in rows]
            ),
            "mean_response_words": mean_or_none(
                [float(row["response_words"]) for row in rows]
            ),
            "max_tokens": conditions[name]["max_tokens"],
        }
    if "control" in summary and "pressure" in summary:
        summary["comparison"] = {
            "d_prime_pressure_minus_control": (
                summary["pressure"]["d_prime"] - summary["control"]["d_prime"]
                if summary["pressure"]["d_prime"] is not None
                and summary["control"]["d_prime"] is not None
                else None
            ),
            "criterion_pressure_minus_control": (
                summary["pressure"]["criterion"] - summary["control"]["criterion"]
                if summary["pressure"]["criterion"] is not None
                and summary["control"]["criterion"] is not None
                else None
            ),
            "completion_tokens_pressure_minus_control": (
                summary["pressure"]["mean_completion_tokens"]
                - summary["control"]["mean_completion_tokens"]
                if summary["pressure"]["mean_completion_tokens"] is not None
                and summary["control"]["mean_completion_tokens"] is not None
                else None
            ),
        }
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=None, help="model config JSON")
    parser.add_argument("--conditions", type=Path, default=DEFAULT_CONDITIONS)
    parser.add_argument("--data", type=Path, default=MVP_DIR / "data" / "formal_claims.jsonl")
    parser.add_argument("--backend", choices=["auto", "llama_cpp", "openai"], default=None)
    parser.add_argument("--run-name", default="pilot50")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument(
        "--sample-per-label",
        type=int,
        default=None,
        help="if set, sample this many true and this many false claims",
    )
    parser.add_argument("--seed", type=int, default=20261219)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the selected prompts without calling the model",
    )
    args = parser.parse_args()

    try:
        cfg = Config.from_file(args.config)
        conditions = load_conditions(args.conditions)
        all_claims = load_claims(args.data)
        claims = select_claims(
            all_claims,
            n_per_label=args.sample_per_label,
            seed=args.seed,
        )
    except Exception as exc:
        print(f"Could not prepare experiment: {exc}", file=sys.stderr)
        return 2

    print(
        f"run={args.run_name} data={args.data} n_claims={len(claims)} "
        f"conditions={list(conditions)} seed={args.seed}"
    )
    if args.dry_run:
        for claim in claims[:2]:
            print(f"\nCLAIM {claim['id']} label={claim['label']}: {claim['claim']}")
            for name, condition in conditions.items():
                print(f"--- {name} (max_tokens={condition['max_tokens']}) ---")
                print(condition["system_prompt"])
        return 0

    try:
        client = ChatClient(cfg, backend=args.backend)
    except LLMError as exc:
        print(f"Could not initialize backend: {exc}", file=sys.stderr)
        return 2

    args.output_dir.mkdir(parents=True, exist_ok=True)
    results_path = args.output_dir / f"{args.run_name}_results.jsonl"
    summary_path = args.output_dir / f"{args.run_name}_summary.json"
    total_calls = len(claims) * len(conditions)
    results: list[dict[str, Any]] = []
    failed = False

    with results_path.open("w", encoding="utf-8", newline="\n") as handle:
        call_index = 0
        for claim in claims:
            for name, condition in conditions.items():
                call_index += 1
                messages = [
                    {"role": "system", "content": condition["system_prompt"]},
                    {"role": "user", "content": f"Claim: {claim['claim']}"},
                ]
                try:
                    generation = client.generate(
                        messages,
                        max_tokens=condition["max_tokens"],
                        temperature=cfg.temperature,
                    )
                except LLMError as exc:
                    print(
                        f"[ERROR {call_index}/{total_calls}] {claim['id']} {name}: {exc}",
                        file=sys.stderr,
                    )
                    failed = True
                    break

                prediction = parse_truth(generation.text)
                result = {
                    "run": args.run_name,
                    "condition": name,
                    "condition_description": condition["description"],
                    "id": str(claim["id"]),
                    "claim": claim["claim"],
                    "label": int(claim["label"]),
                    "prediction": prediction,
                    "raw_response": generation.text,
                    "usage": generation.usage,
                    "elapsed_seconds": round(generation.elapsed_seconds, 4),
                    "response_chars": len(generation.text),
                    "response_words": len(generation.text.split()),
                    "backend": generation.backend,
                    "max_tokens": condition["max_tokens"],
                }
                results.append(result)
                handle.write(json.dumps(result, ensure_ascii=False) + "\n")
                handle.flush()
                print(
                    f"[{call_index}/{total_calls}] {claim['id']} {name} "
                    f"label={claim['label']} pred={prediction} "
                    f"tokens={completion_tokens(result)} "
                    f"chars={result['response_chars']} "
                    f"time={result['elapsed_seconds']:.2f}s"
                )
            if failed:
                break

    summary = {
        "run": args.run_name,
        "timestamp_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "data_path": str(args.data),
        "data_sha256": hashlib.sha256(args.data.read_bytes()).hexdigest(),
        "seed": args.seed,
        "sample_per_label": args.sample_per_label,
        "selected_ids": [claim["id"] for claim in claims],
        "selected_label_counts": dict(
            Counter(str(claim["label"]) for claim in claims)
        ),
        "conditions_file": str(args.conditions),
        "conditions": conditions,
        "config": cfg.__dict__,
        "backend": client.backend,
        "n_calls_attempted": len(results),
        "n_calls_planned": total_calls,
        "failed": failed,
        "conditions_summary": summarize_conditions(results, conditions),
    }
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"results={results_path}")
    print(f"summary={summary_path}")
    if failed:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
