from __future__ import annotations

import json
from pathlib import Path


def normalize_label(value: object) -> int | None:
    """Map common true/false labels to 1/0; return None for non-binary labels."""
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (int, float)) and value in (0, 1):
        return int(value)
    if isinstance(value, str):
        key = value.strip().lower()
        if key in {"1", "true", "support", "supports", "yes", "真"}:
            return 1
        if key in {"0", "false", "refute", "refutes", "no", "假"}:
            return 0
        if key in {"not enough info", "nei", "unsupported"}:
            return None
    return None


def load_claims(path: str | Path) -> list[dict[str, object]]:
    """Load the canonical JSONL format: one claim with a binary label per line."""
    data_path = Path(path)
    claims: list[dict[str, object]] = []
    with data_path.open("r", encoding="utf-8") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{data_path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(item, dict):
                raise ValueError(f"{data_path}:{line_number}: expected a JSON object")

            claim = item.get("claim") or item.get("text") or item.get("statement")
            if not isinstance(claim, str) or not claim.strip():
                raise ValueError(f"{data_path}:{line_number}: missing non-empty 'claim'")
            label = normalize_label(item.get("label"))
            if label is None:
                raise ValueError(
                    f"{data_path}:{line_number}: label must be 1/0, true/false, "
                    "or supports/refutes (NOT ENOUGH INFO must be filtered first)"
                )
            claim_id = str(item.get("id") or f"claim-{len(claims) + 1:04d}")
            claims.append({"id": claim_id, "claim": claim.strip(), "label": label})

    if not claims:
        raise ValueError(f"{data_path}: no claims found")
    return claims
