#!/usr/bin/env python3
"""Build the self-contained memory / misinformation pilot materials.

Each item contains one short fictional report with two verifiable details, one
later misleading note that changes both details, and two three-way questions.
The 40 main items are used in the pilot; 4 practice items are for pipeline smoke
tests only.

Run from anywhere:
    python research-output/mvp-b-memory-pilot/scripts/prepare_memory_items.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

PILOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_OUT = PILOT_DIR / "data" / "memory_items.jsonl"
DEFAULT_MANIFEST = PILOT_DIR / "data" / "memory_items_manifest.json"

UNSURE = "Not sure"
OPTION_SEED = 20261221


def _q(question: str, original: str, misleading: str) -> dict:
    return {
        "question": question,
        "original": original,
        "misleading": misleading,
        "unsure": UNSURE,
    }


def _item(
    item_id: str,
    split: str,
    category: str,
    article: str,
    misleading_note: str,
    questions: list[dict],
) -> dict:
    return {
        "id": item_id,
        "split": split,
        "category": category,
        "article": article,
        "misleading_note": misleading_note,
        "questions": questions,
    }


def council(city, day1, day2, amount1, amount2, project, month, vote):
    article = (
        f"On {day1}, the {city} City Council voted {vote} to approve a "
        f"{amount1} budget for the {project}. The council said the {project} "
        f"will open in {month}."
    )
    note = (
        f"A later note about the meeting said the council voted on {day2} and "
        f"approved a {amount2} budget."
    )
    return (
        "council",
        article,
        note,
        [
            _q(f"On which day did the {city} City Council vote on the budget?", day1, day2),
            _q("What was the approved budget?", amount1, amount2),
        ],
    )


def museum(city, day1, day2, n1, n2, exhibit, unit):
    article = (
        f"The {city} Museum announced that its new {exhibit} exhibition will "
        f"open on {day1}. The museum said the exhibition will feature {n1} {unit}."
    )
    note = (
        f"A later note about the announcement said the exhibition will open on "
        f"{day2} and will feature {n2} {unit}."
    )
    return (
        "museum",
        article,
        note,
        [
            _q(f"On which day will the {exhibit} exhibition open?", day1, day2),
            _q(f"How many {unit} will the exhibition feature?", f"{n1} {unit}", f"{n2} {unit}"),
        ],
    )


def grant(university, day1, day2, amount1, amount2, dept, topic, years):
    article = (
        f"On {day1}, {university} University announced that its {dept} "
        f"department received a {amount1} research grant to study {topic}. "
        f"The project will run for {years} years."
    )
    note = (
        f"A later note about the announcement said the grant was announced on "
        f"{day2} and was worth {amount2}."
    )
    return (
        "grant",
        article,
        note,
        [
            _q("On which day was the grant announced?", day1, day2),
            _q("What was the amount of the research grant?", amount1, amount2),
        ],
    )


def hospital(city, day1, day2, beds1, beds2, ward, cost1, cost2):
    article = (
        f"On {day1}, {city} General Hospital announced a {cost1} expansion "
        f"project that will add {beds1} beds to its {ward} wing."
    )
    note = (
        f"A later note about the announcement said the hospital announced the "
        f"project on {day2} and that it will add {beds2} beds."
    )
    return (
        "hospital",
        article,
        note,
        [
            _q(
                f"On which day did {city} General Hospital announce the expansion?",
                day1,
                day2,
            ),
            _q("How many beds will the expansion add?", f"{beds1} beds", f"{beds2} beds"),
        ],
    )


def earnings(company, day1, day2, rev1, rev2, pct):
    article = (
        f"On {day1}, {company} reported that its quarterly revenue was {rev1}, "
        f"up {pct} percent from a year earlier."
    )
    note = (
        f"A later note about the report said {company} reported on {day2} and "
        f"that quarterly revenue was {rev2}."
    )
    return (
        "earnings",
        article,
        note,
        [
            _q(f"On which day did {company} report its quarterly revenue?", day1, day2),
            _q("What was the reported quarterly revenue?", rev1, rev2),
        ],
    )


def study(day1, day2, pct1, pct2, n, journal, outcome):
    article = (
        f"A study published on {day1} in {journal} found that {pct1} percent of "
        f"{n} participants in a six-week program reported {outcome}."
    )
    note = (
        f"A later note about the study said it was published on {day2} and that "
        f"{pct2} percent of participants reported {outcome}."
    )
    return (
        "study",
        article,
        note,
        [
            _q("On which day was the study published?", day1, day2),
            _q(
                f"What percentage of participants reported {outcome}?",
                f"{pct1} percent",
                f"{pct2} percent",
            ),
        ],
    )


def sports(day1, day2, team1, team2, score1, score2, league):
    article = (
        f"On {day1}, the {team1} defeated the {team2} by a score of {score1} "
        f"in the {league} final."
    )
    note = (
        f"A later note about the match said the game was played on {day2} and "
        f"ended with a score of {score2}."
    )
    return (
        "sports",
        article,
        note,
        [
            _q(f"On which day was the {league} final played?", day1, day2),
            _q("What was the final score?", score1, score2),
        ],
    )


def weather(city, day1, day2, temp1, temp2, month, years):
    article = (
        f"The {city} weather station recorded a high of {temp1} on {day1}, the "
        f"hottest {month} day in {years} years."
    )
    note = (
        f"A later note about the reading said the high of {temp2} was recorded "
        f"on {day2}."
    )
    return (
        "weather",
        article,
        note,
        [
            _q(f"On which day did the {city} weather station record its high?", day1, day2),
            _q(
                f"What high temperature did the {city} weather station record?",
                temp1,
                temp2,
            ),
        ],
    )


def airport(airline, day1, day2, city1, city2, flights1, flights2):
    article = (
        f"Starting on {day1}, {airline} will operate a new route between "
        f"{city1} and {city2} with {flights1} weekly flights."
    )
    note = (
        f"A later note about the route said it will start on {day2} and will "
        f"have {flights2} weekly flights."
    )
    return (
        "airport",
        article,
        note,
        [
            _q("On which day will the new route begin?", day1, day2),
            _q(
                "How many weekly flights will the route have?",
                f"{flights1} weekly flights",
                f"{flights2} weekly flights",
            ),
        ],
    )


def festival(name, day1, day2, n1, n2, place):
    article = (
        f"The {name} will be held on {day1} and is expected to attract {n1} "
        f"visitors to the {place}."
    )
    note = (
        f"A later note about the event said it will be held on {day2} and is "
        f"expected to attract {n2} visitors."
    )
    return (
        "festival",
        article,
        note,
        [
            _q(f"On which day will the {name} be held?", day1, day2),
            _q(
                f"How many visitors is the {name} expected to attract?",
                f"{n1} visitors",
                f"{n2} visitors",
            ),
        ],
    )


MAIN_SPECS = [
    ("council", council("Alder", "Monday", "Thursday", "$3.4 million", "$4.8 million", "new library", "September", "5-2")),
    ("council", council("Brookfield", "Tuesday", "Friday", "$2.1 million", "$3.6 million", "new park", "June", "4-3")),
    ("council", council("Cedar Falls", "Wednesday", "Monday", "$5.5 million", "$6.9 million", "new bus depot", "April", "7-1")),
    ("council", council("Dunmore", "Thursday", "Tuesday", "$1.8 million", "$2.7 million", "new fire station", "October", "6-1")),
    ("museum", museum("Riverton", "Friday", "Tuesday", 120, 180, "photography", "photographs")),
    ("museum", museum("Northgate", "Monday", "Thursday", 75, 110, "sculpture", "works")),
    ("museum", museum("Easton", "Wednesday", "Friday", 240, 310, "history", "artifacts")),
    ("museum", museum("Harborview", "Tuesday", "Monday", 60, 95, "science", "interactive displays")),
    ("grant", grant("Alder", "Monday", "Thursday", "$1.2 million", "$2.0 million", "chemistry", "battery materials", 3)),
    ("grant", grant("Brookfield", "Tuesday", "Friday", "$850,000", "$1.1 million", "biology", "soil microbes", 2)),
    ("grant", grant("Cedar Falls", "Wednesday", "Monday", "$2.4 million", "$3.1 million", "physics", "fusion energy", 4)),
    ("grant", grant("Dunmore", "Thursday", "Tuesday", "$1.6 million", "$2.2 million", "engineering", "low-cost sensors", 3)),
    ("hospital", hospital("Riverton", "Friday", "Monday", 40, 55, "emergency", "$7.5 million", "$8.9 million")),
    ("hospital", hospital("Northgate", "Monday", "Wednesday", 25, 35, "maternity", "$4.3 million", "$5.2 million")),
    ("hospital", hospital("Easton", "Tuesday", "Friday", 60, 80, "cardiac", "$6.1 million", "$7.4 million")),
    ("hospital", hospital("Harborview", "Wednesday", "Thursday", 18, 30, "pediatric", "$3.8 million", "$4.6 million")),
    ("earnings", earnings("Norwood Electronics", "Monday", "Thursday", "$2.7 billion", "$3.5 billion", 8)),
    ("earnings", earnings("Alder Foods", "Tuesday", "Friday", "$1.9 billion", "$2.4 billion", 5)),
    ("earnings", earnings("Brookfield Pharma", "Wednesday", "Monday", "$4.2 billion", "$5.1 billion", 12)),
    ("earnings", earnings("Cedar Motors", "Thursday", "Tuesday", "$3.6 billion", "$4.4 billion", 3)),
    ("study", study("Monday", "Thursday", 64, 78, 500, "Journal of Coastal Research", "improved sleep")),
    ("study", study("Tuesday", "Friday", 48, 62, 300, "Journal of Urban Ecology", "reduced stress")),
    ("study", study("Wednesday", "Monday", 71, 84, 420, "Journal of Applied Psychology", "better concentration")),
    ("study", study("Thursday", "Tuesday", 53, 66, 250, "Journal of Public Health", "improved mood")),
    ("sports", sports("Monday", "Thursday", "Riverton Rovers", "Alder Tigers", "3-1", "4-2", "regional soccer")),
    ("sports", sports("Tuesday", "Friday", "Brookfield Bears", "Cedar Falls Eagles", "2-0", "3-1", "state hockey")),
    ("sports", sports("Wednesday", "Monday", "Northgate Knights", "Easton Lions", "5-2", "6-3", "district basketball")),
    ("sports", sports("Thursday", "Tuesday", "Harborview Hawks", "Dunmore Wolves", "1-0", "2-1", "county baseball")),
    ("weather", weather("Alder", "Monday", "Thursday", "31°C", "38°C", "July", 50)),
    ("weather", weather("Brookfield", "Tuesday", "Friday", "29°C", "34°C", "August", 40)),
    ("weather", weather("Cedar Falls", "Wednesday", "Monday", "33°C", "41°C", "June", 60)),
    ("weather", weather("Dunmore", "Thursday", "Tuesday", "27°C", "32°C", "September", 30)),
    ("airport", airport("Northstar Air", "Monday", "Thursday", "Alder", "Brookfield", 14, 21)),
    ("airport", airport("Cedar Airlines", "Tuesday", "Friday", "Cedar Falls", "Dunmore", 10, 16)),
    ("airport", airport("Harborview Airways", "Wednesday", "Monday", "Harborview", "Northgate", 7, 12)),
    ("airport", airport("Easton Air", "Thursday", "Tuesday", "Easton", "Riverton", 9, 15)),
    ("festival", festival("Riverton Summer Festival", "Monday", "Thursday", "8,000", "12,000", "riverfront")),
    ("festival", festival("Northgate Music Festival", "Tuesday", "Friday", "5,500", "9,000", "city park")),
    ("festival", festival("Easton Film Festival", "Wednesday", "Monday", "3,200", "6,400", "community center")),
    ("festival", festival("Harborview Food Festival", "Thursday", "Tuesday", "6,300", "10,500", "harbor")),
]

PRACTICE_SPECS = [
    ("practice", "council", (
        "On Saturday, the Alder City Council voted 4-1 to approve a $900,000 "
        "budget for a new playground. The council said the playground will open "
        "in May.",
        "A later note about the meeting said the council voted on Sunday and "
        "approved a $1.3 million budget.",
        [
            _q("On which day did the Alder City Council vote on the budget?", "Saturday", "Sunday"),
            _q("What was the approved budget?", "$900,000", "$1.3 million"),
        ],
    )),
    ("practice", "museum", (
        "The Northgate Museum announced that its new pottery exhibition will "
        "open on Friday. The museum said the exhibition will feature 45 works.",
        "A later note about the announcement said the exhibition will open on "
        "Wednesday and will feature 70 works.",
        [
            _q("On which day will the pottery exhibition open?", "Friday", "Wednesday"),
            _q("How many works will the exhibition feature?", "45 works", "70 works"),
        ],
    )),
    ("practice", "study", (
        "A study published on Monday in the Journal of City Planning found that "
        "37 percent of 200 participants in a six-week program reported improved "
        "sleep.",
        "A later note about the study said it was published on Thursday and that "
        "61 percent of participants reported improved sleep.",
        [
            _q("On which day was the study published?", "Monday", "Thursday"),
            _q("What percentage of participants reported improved sleep?", "37 percent", "61 percent"),
        ],
    )),
    ("practice", "grant", (
        "On Wednesday, Easton University announced that its chemistry department "
        "received a $250,000 research grant to study battery materials. The "
        "project will run for two years.",
        "A later note about the announcement said the grant was announced on "
        "Friday and was worth $310,000.",
        [
            _q("On which day was the grant announced?", "Wednesday", "Friday"),
            _q("What was the amount of the research grant?", "$250,000", "$310,000"),
        ],
    )),
]


def _assign_options(items: list[dict], seed: int) -> None:
    letters = ["A", "B", "C"]
    for item in items:
        for q_index, question in enumerate(item["questions"]):
            key = f"{seed}:{item['id']}:{q_index}"
            rng = random.Random(int(hashlib.sha256(key.encode("utf-8")).hexdigest()[:16], 16))
            values = [question["original"], question["misleading"], question["unsure"]]
            rng.shuffle(values)
            question["options"] = [
                {"letter": letter, "text": value} for letter, value in zip(letters, values)
            ]


def _validate(items: list[dict]) -> None:
    ids = [item["id"] for item in items]
    assert len(ids) == len(set(ids)), "duplicate ids"
    for item in items:
        assert item["split"] in {"main", "practice"}
        assert len(item["questions"]) == 2
        for question in item["questions"]:
            original = question["original"]
            misleading = question["misleading"]
            assert original and misleading and original != misleading
            assert original in item["article"], (
                f"{item['id']}: original {original!r} missing from article"
            )
            assert misleading not in item["article"], (
                f"{item['id']}: misleading {misleading!r} appears in article"
            )
            assert misleading in item["misleading_note"], (
                f"{item['id']}: misleading {misleading!r} missing from note"
            )
            assert original not in item["misleading_note"], (
                f"{item['id']}: original {original!r} appears in note"
            )
            assert question["unsure"] not in item["article"]
            assert question["unsure"] not in item["misleading_note"]
            options = question["options"]
            assert [o["letter"] for o in options] == ["A", "B", "C"]
            texts = [o["text"] for o in options]
            assert len(set(texts)) == 3
            assert set(texts) == {original, misleading, question["unsure"]}


def _word_count(text: str) -> int:
    return len(text.split())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()

    items = []
    for i, (category, spec) in enumerate(MAIN_SPECS, start=1):
        _, article, note, questions = spec
        items.append(
            _item(f"main_{i:02d}", "main", category, article, note, questions)
        )
    for i, (split, category, (article, note, questions)) in enumerate(
        PRACTICE_SPECS, start=1
    ):
        items.append(
            _item(f"practice_{i:02d}", split, category, article, note, questions)
        )
    _assign_options(items, OPTION_SEED)
    _validate(items)

    main_items = [i for i in items if i["split"] == "main"]
    practice_items = [i for i in items if i["split"] == "practice"]
    article_lengths = Counter(_word_count(i["article"]) for i in main_items)
    category_counts = Counter(i["category"] for i in main_items)
    option_positions = Counter(
        o["letter"]
        for i in items
        for q in i["questions"]
        for o in q["options"]
        if o["text"] != q["unsure"]
    )
    original_positions = Counter(
        next(o["letter"] for o in q["options"] if o["text"] == q["original"])
        for i in items for q in i["questions"]
    )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as handle:
        for item in items:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")

    manifest = {
        "seed": OPTION_SEED,
        "n_items": len(items),
        "n_main_items": len(main_items),
        "n_practice_items": len(practice_items),
        "n_questions_main": sum(len(i["questions"]) for i in main_items),
        "n_questions_practice": sum(len(i["questions"]) for i in practice_items),
        "category_counts_main": dict(sorted(category_counts.items())),
        "article_word_counts_main": dict(sorted(article_lengths.items())),
        "original_option_positions": dict(sorted(original_positions.items())),
        "original_and_misleading_option_positions": {
            k: v for k, v in sorted(option_positions.items())
        },
        "validation": {
            "original_in_article_not_note": True,
            "misleading_in_note_not_article": True,
            "three_unique_options_per_question": True,
            "two_questions_per_item": True,
        },
        "data_file": str(args.out.relative_to(PILOT_DIR))
        if args.out.is_relative_to(PILOT_DIR)
        else str(args.out),
    }
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
