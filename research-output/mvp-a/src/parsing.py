from __future__ import annotations

import re


_EXPLICIT_ANSWER = re.compile(
    r"(?:final\s+answer|answer|label|答案|最终答案)\s*[:：]\s*(TRUE|FALSE|真|假)",
    re.IGNORECASE,
)
_TRUE_TOKEN = re.compile(r"(?<![A-Za-z])(TRUE|真)(?![A-Za-z])", re.IGNORECASE)
_FALSE_TOKEN = re.compile(r"(?<![A-Za-z])(FALSE|假)(?![A-Za-z])", re.IGNORECASE)


def parse_truth(text: str) -> int | None:
    """Return 1 for true, 0 for false, and None when no unique label is found."""
    if not text:
        return None

    explicit = _EXPLICIT_ANSWER.findall(text)
    if explicit:
        return _label_to_int(explicit[-1])

    true_hits = _TRUE_TOKEN.findall(text)
    false_hits = _FALSE_TOKEN.findall(text)
    if true_hits and not false_hits:
        return 1
    if false_hits and not true_hits:
        return 0
    return None


def _label_to_int(label: str) -> int:
    return 1 if label.strip().lower() in {"true", "真"} else 0
