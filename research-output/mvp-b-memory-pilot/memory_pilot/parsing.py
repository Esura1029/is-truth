from __future__ import annotations

import re
from typing import Any, Mapping


def _extract(text: str, number: int) -> str | None:
    letter = r"(?:\*\*)?[\(\[]?([ABC])[\)\]]?(?:\*\*)?"
    tagged = re.compile(
        rf"(?i)\bq(?:uestion)?\s*{number}\s*\*?\*?\s*[:：=]\s*\*?\*?\s*"
        rf"(?:option\s*)?{letter}"
    )
    plain = re.compile(rf"(?im)^\s*{number}\s*[.:：]\s*(?:option\s*)?{letter}")
    matches: list[tuple[int, str]] = []
    matches.extend((m.start(), m.group(1)) for m in tagged.finditer(text))
    matches.extend((m.start(), m.group(1)) for m in plain.finditer(text))
    if not matches:
        return None
    return max(matches, key=lambda pair: pair[0])[1]


def parse_choices(text: str) -> list[str | None]:
    """Return the final Q1/Q2 letter choices, or None where unparseable."""
    return [_extract(text, 1), _extract(text, 2)]


def classify_choice(
    choice: str | None, question: Mapping[str, Any]
) -> str | None:
    if choice is None:
        return None
    options = {option["letter"]: option["text"] for option in question["options"]}
    selected = options.get(choice.upper())
    if selected == question["original"]:
        return "original"
    if selected == question["misleading"]:
        return "misleading"
    if selected == question["unsure"]:
        return "unsure"
    return None
