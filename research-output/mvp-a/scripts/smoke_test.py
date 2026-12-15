#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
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


SYSTEM_PROMPT = (
    "You are a careful fact-checker. Decide whether each claim is true or false "
    "using only your knowledge. Do not use tools or web search. "
    "Reply with exactly one word: TRUE or FALSE."
)


def _resolve_input(value: str | None, default: Path) -> Path:
    if value is None:
        return default
    path = Path(value).expanduser()
    if path.is_absolute():
        return path
    cwd_path = Path.cwd() / path
    return cwd_path if cwd_path.exists() else MVP_DIR / path


def write_report(path: Path, report: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a tiny end-to-end truth-judgment test.")
    parser.add_argument("--config", default=None, help="path to config JSON")
    parser.add_argument("--backend", choices=["auto", "llama_cpp", "openai"], default=None)
    parser.add_argument("--model", default=None, help="override model_path or first shard")
    parser.add_argument("--api-base", default=None, help="override OpenAI-compatible base URL")
    parser.add_argument("--api-model", default=None, help="override API model name")
    parser.add_argument("--data", default=None, help="claim JSONL (default: data/smoke_claims.jsonl)")
    parser.add_argument("--limit", type=int, default=None, help="limit the number of claims")
    parser.add_argument(
        "--output",
        default=str(MVP_DIR / "results" / "smoke_results.json"),
        help="where to write the JSON report",
    )
    parser.add_argument(
        "--max-unparsed",
        type=int,
        default=0,
        help="maximum number of answers without a unique TRUE/FALSE label",
    )
    args = parser.parse_args()

    cfg = Config.from_file(args.config)
    if args.model:
        cfg.model_path = args.model
    if args.api_base:
        cfg.api_base = args.api_base
    if args.api_model:
        cfg.api_model = args.api_model

    data_path = _resolve_input(args.data, MVP_DIR / "data" / "smoke_claims.jsonl")
    try:
        claims = load_claims(data_path)
    except Exception as exc:
        print(f"Could not load data: {exc}", file=sys.stderr)
        return 2
    if args.limit is not None:
        if args.limit <= 0:
            print("--limit must be positive", file=sys.stderr)
            return 2
        claims = claims[: args.limit]
    if args.max_unparsed < 0:
        print("--max-unparsed must be non-negative", file=sys.stderr)
        return 2

    try:
        client = ChatClient(cfg, backend=args.backend)
    except LLMError as exc:
        print(f"Could not initialize the model backend: {exc}", file=sys.stderr)
        return 2

    print(f"backend={client.backend} data={data_path} n={len(claims)}")
    results: list[dict[str, Any]] = []
    failed = False

    for index, claim in enumerate(claims, start=1):
        claim_id = str(claim["id"])
        label = int(claim["label"])
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Claim: {claim['claim']}"},
        ]
        try:
            generation = client.generate(messages)
        except LLMError as exc:
            print(f"[ERROR] {claim_id}: {exc}", file=sys.stderr)
            results.append(
                {
                    "id": claim_id,
                    "claim": claim["claim"],
                    "label": label,
                    "prediction": None,
                    "error": str(exc),
                }
            )
            failed = True
            break

        prediction = parse_truth(generation.text)
        results.append(
            {
                "id": claim_id,
                "claim": claim["claim"],
                "label": label,
                "prediction": prediction,
                "raw_response": generation.text,
                "elapsed_seconds": generation.elapsed_seconds,
                "usage": generation.usage,
            }
        )
        prediction_text = "UNPARSED" if prediction is None else ("TRUE" if prediction else "FALSE")
        print(
            f"[{index}/{len(claims)}] {claim_id}: label={label} "
            f"pred={prediction_text} time={generation.elapsed_seconds:.1f}s"
        )

    parsed = [
        (int(result["label"]), int(result["prediction"]))
        for result in results
        if result.get("prediction") is not None
    ]
    unparsed = sum(1 for result in results if result.get("prediction") is None)
    sdt = None
    sdt_error = None
    if parsed:
        try:
            sdt = asdict(compute_sdt_from_rows(parsed))
        except ValueError as exc:
            sdt_error = str(exc)
    accuracy = (
        sum(1 for label, prediction in parsed if label == prediction) / len(parsed)
        if parsed
        else None
    )

    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "backend": client.backend,
        "model_path": cfg.model_path,
        "api_base": cfg.api_base,
        "api_model": cfg.api_model,
        "data_path": str(data_path),
        "config": cfg.__dict__,
        "n": len(claims),
        "completed": len(results),
        "unparsed": unparsed,
        "accuracy": accuracy,
        "sdt": sdt,
        "sdt_error": sdt_error,
        "results": results,
    }
    output_path = Path(args.output).expanduser()
    write_report(output_path, report)
    print(f"report={output_path}")

    if sdt:
        print(
            f"d_prime={sdt['d_prime']:.3f} criterion={sdt['criterion']:.3f} "
            f"accuracy={accuracy:.3f} unparsed={unparsed}"
        )
    else:
        print(f"d_prime unavailable: {sdt_error or 'no parsed predictions'}")

    if failed:
        return 2
    if unparsed > args.max_unparsed:
        print(
            f"Too many unparsed answers: {unparsed} > {args.max_unparsed}",
            file=sys.stderr,
        )
        return 1
    if sdt is None:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
