#!/usr/bin/env python3
"""Run the memory / misinformation pilot on one model config.

The script writes one JSONL row per item x condition and is resumable: rows
already present for the same (item_id, condition) are skipped unless
--overwrite is passed.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


PILOT_DIR = Path(__file__).resolve().parents[1]
MVP_A_DIR = PILOT_DIR.parent / "mvp-a"
sys.path.insert(0, str(PILOT_DIR))
sys.path.insert(0, str(MVP_A_DIR))

from memory_pilot.parsing import classify_choice, parse_choices  # noqa: E402
from memory_pilot.prompts import build_prompt  # noqa: E402
from src.config import Config  # noqa: E402
from src.llm_client import ChatClient, LLMError  # noqa: E402


DEFAULT_DATA = PILOT_DIR / "data" / "memory_items.jsonl"
DEFAULT_VIGNETTES = PILOT_DIR / "configs" / "vignettes_memory.json"
DEFAULT_CONDITIONS = PILOT_DIR / "configs" / "conditions_memory.json"
DEFAULT_CONFIG = MVP_A_DIR / "configs" / "smoke.json"
DEFAULT_OUTPUT_DIR = PILOT_DIR / "results"


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_items(path: Path, split: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            item = json.loads(line)
            if split == "all" or item["split"] == split:
                rows.append(item)
    if not rows:
        raise ValueError(f"No items for split={split!r} in {path}")
    return rows


def _existing_keys(path: Path) -> set[tuple[str, str]]:
    if not path.exists():
        return set()
    keys: set[tuple[str, str]] = set()
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            keys.add((row.get("item_id"), row.get("condition")))
    return keys


def _selected_text(question: dict[str, Any], letter: str | None) -> str | None:
    if letter is None:
        return None
    for option in question["options"]:
        if option["letter"] == letter:
            return option["text"]
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--vignettes", type=Path, default=DEFAULT_VIGNETTES)
    parser.add_argument("--conditions", type=Path, default=DEFAULT_CONDITIONS)
    parser.add_argument(
        "--split", choices=["main", "practice", "all"], default="main"
    )
    parser.add_argument("--run-name", required=True)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--backend", default="llama_cpp")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--max-items", type=int, default=None)
    args = parser.parse_args()

    try:
        cfg = Config.from_file(args.config)
        vignettes = _load_json(args.vignettes)
        conditions = _load_json(args.conditions)
        items = _load_items(args.data, args.split)
    except Exception as exc:
        print(f"Could not load inputs: {exc}", file=sys.stderr)
        return 2

    if args.max_items is not None:
        items = items[: args.max_items]

    # Validate that every item has the same prompt word count across conditions.
    built: dict[tuple[str, str], Any] = {}
    word_counts: dict[str, list[int]] = {name: [] for name in conditions}
    char_counts: dict[str, list[int]] = {name: [] for name in conditions}
    for item in items:
        for name, spec in conditions.items():
            prompt = build_prompt(item, name, spec, vignettes)
            built[(item["id"], name)] = prompt
            text = prompt.system + "\n" + prompt.user
            word_counts[name].append(len(text.split()))
            char_counts[name].append(len(text))
    baseline_name = next(iter(conditions))
    for name in conditions:
        if word_counts[name] != word_counts[baseline_name]:
            raise ValueError(
                f"Prompt word counts differ between {baseline_name} and {name}"
            )

    prompt_stats = {
        name: {
            "word_counts": word_counts[name],
            "char_min": min(char_counts[name]),
            "char_max": max(char_counts[name]),
        }
        for name in conditions
    }

    if args.dry_run:
        total = len(items) * len(conditions)
        print(
            json.dumps(
                {
                    "dry_run": True,
                    "n_items": len(items),
                    "n_conditions": len(conditions),
                    "n_calls": total,
                    "split": args.split,
                    "prompt_word_counts_equal_across_conditions": True,
                    "prompt_stats": prompt_stats,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    try:
        client = ChatClient(cfg, backend=args.backend)
    except LLMError as exc:
        print(f"Could not initialize backend: {exc}", file=sys.stderr)
        return 2

    args.output_dir.mkdir(parents=True, exist_ok=True)
    results_path = args.output_dir / f"{args.run_name}.jsonl"
    if args.overwrite and results_path.exists():
        results_path.unlink()
    existing = _existing_keys(results_path)

    total = len(items) * len(conditions)
    done = 0
    with results_path.open("a", encoding="utf-8") as handle:
        for item in items:
            for name, spec in conditions.items():
                if (item["id"], name) in existing:
                    done += 1
                    continue
                prompt = built[(item["id"], name)]
                messages = [
                    {"role": "system", "content": prompt.system},
                    {"role": "user", "content": prompt.user},
                ]
                try:
                    generation = client.generate(
                        messages,
                        max_tokens=int(spec.get("max_tokens", cfg.max_tokens)),
                        temperature=args.temperature,
                    )
                except LLMError as exc:
                    print(
                        f"Generation failed for {item['id']} / {name}: {exc}",
                        file=sys.stderr,
                    )
                    print(f"Partial results saved to {results_path}", file=sys.stderr)
                    return 2

                choices = parse_choices(generation.text)
                question_results = []
                for index, (question, choice) in enumerate(
                    zip(item["questions"], choices), start=1
                ):
                    question_results.append(
                        {
                            "index": index,
                            "question": question["question"],
                            "choice": choice,
                            "selected_text": _selected_text(question, choice),
                            "outcome": classify_choice(choice, question),
                        }
                    )
                row = {
                    "run_name": args.run_name,
                    "timestamp_utc": _now(),
                    "model_path": cfg.model_path,
                    "backend": generation.backend,
                    "temperature": args.temperature,
                    "condition": name,
                    "item_id": item["id"],
                    "category": item["category"],
                    "split": item["split"],
                    "pre_vignette": prompt.pre_vignette,
                    "post_vignette": prompt.post_vignette,
                    "choices": choices,
                    "outcomes": [r["outcome"] for r in question_results],
                    "unparsed_questions": sum(r["outcome"] is None for r in question_results),
                    "question_results": question_results,
                    "raw_response": generation.text,
                    "response_words": len(generation.text.split()),
                    "usage": generation.usage,
                    "elapsed_seconds": round(generation.elapsed_seconds, 4),
                    "prompt_chars": len(prompt.system) + len(prompt.user),
                    "prompt_words": len((prompt.system + "\n" + prompt.user).split()),
                    "system_prompt": prompt.system,
                    "user_prompt": prompt.user,
                }
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
                handle.flush()
                done += 1
                print(
                    f"[{done}/{total}] {item['id']} {name}: "
                    f"choices={choices} outcomes={row['outcomes']} "
                    f"{generation.elapsed_seconds:.2f}s",
                    flush=True,
                )

    rows = []
    for line in results_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    meta = {
        "run_name": args.run_name,
        "timestamp_utc": _now(),
        "config_path": str(args.config.resolve()),
        "model_path": cfg.model_path,
        "backend": client.backend,
        "temperature": args.temperature,
        "split": args.split,
        "n_items": len(items),
        "n_conditions": len(conditions),
        "n_expected_rows": total,
        "n_rows": len(rows),
        "conditions": list(conditions),
        "results_file": str(results_path.resolve()),
        "prompt_word_counts_equal_across_conditions": True,
        "prompt_stats": prompt_stats,
        "rows_by_condition": dict(sorted(Counter(r["condition"] for r in rows).items())),
        "unparsed_questions_total": sum(
            r["unparsed_questions"] for r in rows
        ),
    }
    meta_path = args.output_dir / f"{args.run_name}_run_meta.json"
    meta_path.write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"wrote {results_path} ({len(rows)} rows)")
    print(f"wrote {meta_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
