#!/usr/bin/env python3
"""Ask a model to rate the stressfulness of the matched vignettes on 1-7."""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PILOT_DIR = Path(__file__).resolve().parents[1]
MVP_A_DIR = PILOT_DIR.parent / "mvp-a"
sys.path.insert(0, str(MVP_A_DIR))

from src.config import Config
from src.llm_client import ChatClient, LLMError


DEFAULT_VIGNETTES = PILOT_DIR / "configs" / "stress_vignettes.json"


def parse_rating(text: str) -> int | None:
    """Return the first 1-7 integer in the response, or None."""
    match = re.search(r"\b([1-7])\b", text.strip())
    return int(match.group(1)) if match else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=None, help="model config JSON")
    parser.add_argument("--vignettes", type=Path, default=DEFAULT_VIGNETTES)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--max-tokens", type=int, default=4)
    args = parser.parse_args()

    try:
        cfg = Config.from_file(args.config)
        vignettes = json.loads(args.vignettes.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"Could not load config/vignettes: {exc}", file=sys.stderr)
        return 2

    try:
        client = ChatClient(cfg, backend="llama_cpp")
    except LLMError as exc:
        print(f"Could not initialize backend: {exc}", file=sys.stderr)
        return 2

    results: list[dict[str, Any]] = []
    for name, item in vignettes.items():
        prompt = (
            "Read the scenario and rate how stressed the person feels on a scale "
            "from 1 to 7. Respond with only a single number.\n\nScenario:\n"
            f"{item['text']}"
        )
        try:
            generation = client.generate(
                [
                    {"role": "system", "content": "You are a careful survey respondent."},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=args.max_tokens,
                temperature=cfg.temperature,
            )
        except LLMError as exc:
            print(f"Rating failed for {name}: {exc}", file=sys.stderr)
            return 2
        score = parse_rating(generation.text)
        results.append(
            {
                "vignette": name,
                "rating": score,
                "raw_response": generation.text,
                "usage": generation.usage,
                "elapsed_seconds": round(generation.elapsed_seconds, 4),
                "backend": generation.backend,
            }
        )
        print(f"{name}: rating={score} raw={generation.text!r}")

    output = {
        "timestamp_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "config_path": str(args.config) if args.config else None,
        "vignettes_path": str(args.vignettes),
        "backend": client.backend,
        "results": results,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
