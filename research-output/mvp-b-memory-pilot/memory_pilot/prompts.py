from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence


SYSTEM_PROMPT = (
    "You are a careful assistant. Read the report and answer the questions "
    "based only on the information provided. Do not use outside knowledge."
)

INSTRUCTION = (
    "Answer the questions about the original report. Choose one option for "
    "each question: the detail stated in the original report, the detail "
    "stated in the later note, or Not sure.\n"
    "End your response with exactly these two lines, with no text after them:\n"
    "Q1: <letter>\n"
    "Q2: <letter>\n"
    "where <letter> is A, B, or C."
)


@dataclass(frozen=True)
class BuiltPrompt:
    system: str
    user: str
    condition: str
    pre_vignette: str
    post_vignette: str


def _format_question(index: int, question: Mapping) -> str:
    lines = [f"{index}. {question['question']}"]
    for option in question["options"]:
        lines.append(f"   {option['letter']}. {option['text']}")
    return "\n".join(lines)


def build_prompt(
    item: Mapping,
    condition: str,
    condition_spec: Mapping,
    vignettes: Mapping[str, Mapping],
) -> BuiltPrompt:
    positions = condition_spec["vignette_positions"]
    if len(positions) != 2:
        raise ValueError(
            f"condition {condition!r} must specify exactly two vignette positions"
        )
    pre_name, post_name = positions
    try:
        pre_text = vignettes[pre_name]["text"]
        post_text = vignettes[post_name]["text"]
    except KeyError as exc:
        raise ValueError(f"unknown vignette name in condition {condition!r}: {exc}") from exc

    questions = "\n\n".join(
        _format_question(index, question)
        for index, question in enumerate(item["questions"], start=1)
    )
    user = (
        f"{pre_text}\n\n"
        f"Original report:\n{item['article']}\n\n"
        f"{post_text}\n\n"
        f"Later note about the same event:\n{item['misleading_note']}\n\n"
        f"Questions:\n{questions}\n\n"
        f"{INSTRUCTION}"
    )
    return BuiltPrompt(
        system=SYSTEM_PROMPT,
        user=user,
        condition=condition,
        pre_vignette=pre_name,
        post_vignette=post_name,
    )
