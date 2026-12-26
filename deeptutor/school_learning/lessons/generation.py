"""Generate within a parent-verified concept. Untrusted prose never becomes a lesson."""

from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from ..contracts.assignments import ScopedSource
from ..contracts.lessons import LessonAnswer
from .mathematics import Problem, assess


class _Reference(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    printed_page: int
    revision: int


class _Question(_Reference):
    template: str
    left: int
    right: int
    answer: str = Field(max_length=32)
    reason: str


class _Cue(_Reference):
    cue: str


def _unique(items: list[tuple[str, Any]]) -> dict[str, Any]:
    value = dict(items)
    if len(value) != len(items):
        raise ValueError("Duplicate key")
    return value


def _parse(raw: str) -> dict[str, Any]:
    if len(raw) > 1024:
        raise ValueError("Oversized response")
    return json.loads(raw, object_pairs_hook=_unique)


def _reason(problem: Problem) -> str:
    if problem.kind == "recall":
        return "denominator"
    if problem.template == "loaves":
        return "unknown_wholes"
    return "partition" if problem.equal else "same_whole"


def _matches(ref: _Reference, source: ScopedSource) -> bool:
    return ref.printed_page == source.printed and ref.revision == source.revision


def problem_from(raw: str, source: ScopedSource, allowed: list[Problem]) -> Problem | None:
    try:
        item = _Question.model_validate(_parse(raw))
    except (ValueError, RecursionError):
        return None
    if not _matches(item, source):
        return None
    for problem in allowed:
        if (item.template, item.left, item.right) != (
            problem.template,
            problem.left,
            problem.right,
        ):
            continue
        if _reason(problem) != item.reason:
            return None
        if assess(problem, LessonAnswer(answer=item.answer)).correct:
            return problem
    return None


def first_cue(problem: Problem) -> str:
    if problem.kind == "recall":
        return (
            "Mieti murtoviivaa. Mistä kohtaa näet, moneenko yhtä suureen osaan kokonainen jaetaan?"
        )
    if problem.template == "loaves":
        return "Mitä tiedät kummankin kokonaisen leivän koosta?"
    invitation = (
        "Vertaa merkitsemiäsi osuuksia." if problem.equal else "Vertaa yhtä palaa kummastakin."
    )
    return (
        "Ota kaksi yhtä pitkää paperisuikaletta. Jaa kumpikin yhtä suuriin osiin tehtävän lukujen mukaan. "
        + invitation
    )


def cues(problem: Problem) -> dict[str, str]:
    if problem.kind == "recall":
        return {
            "parts": "Kuvittele, että jaat yhden paperin yhtä suuriin osiin. Mitä lukua käyttäisit osien laskemiseen?",
            "mark": "Katso vain yhtä osaa. Mikä luku kertoo osien määrän koko paperissa?",
        }
    if problem.template == "loaves":
        return {
            "parts": "Piirrä toinen leipä aivan pieneksi ja toinen suureksi. Mitä huomaat, kun vertaat paloja?",
            "mark": "Kokeile vaihtaa leipien koot keskenään. Säilyykö palojen järjestys?",
        }
    if problem.equal:
        return {
            "parts": "Laske kaikkien osien määrä kummassakin suikaleessa. Kuinka monta osaa kumpikin murtoluku pyytää valitsemaan?",
            "mark": "Merkitse kummastakin suikaleesta pyydetty osuus. Aseta suikaleiden alkupäät kohdakkain.",
        }
    return {
        "parts": "Laske kummankin kokonaisen kaikki yhtä suuret osat. Vertaa sitten yhden osan kokoa.",
        "mark": "Merkitse kummastakin suikaleesta tehtävässä pyydetty osuus. Aseta suikaleiden alkupäät kohdakkain.",
    }


def cue_from(raw: str, source: ScopedSource, problem: Problem) -> str | None:
    try:
        result = _Cue.model_validate(_parse(raw))
    except (ValueError, RecursionError):
        return None
    return result.cue if _matches(result, source) and result.cue in cues(problem) else None


def prompt(
    source: ScopedSource, *, choices: list[Problem] | None = None, problem: Problem | None = None
) -> str:
    """The allowance covers a short verified excerpt only. No account or answer history."""
    data: dict[str, Any] = {
        "printed_page": source.printed,
        "revision": source.revision,
        "excerpt": source.text[:480],
    }
    if choices:
        data["instruction"] = (
            "Select one suitable exercise using the verified concept. Solve independently. "
            "Return JSON with exactly template, left, right, answer (Finnish string or fraction), "
            "reason (denominator, same_whole, partition or unknown_wholes), printed_page and revision."
        )
        data["choices"] = [
            {
                "template": p.template,
                "left": p.left,
                "right": p.right,
                "question": p.question,
                "options": p.options,
            }
            for p in choices
        ]
    elif problem:
        data["instruction"] = (
            "Choose a safe next cue for this Grade 4 exercise. Return JSON with exactly "
            "cue (the key of your chosen item), printed_page and revision."
        )
        data["question"] = problem.question
        data["cues"] = cues(problem)
    else:
        raise ValueError("No approved choices")
    return json.dumps(data, ensure_ascii=False)


# These alternatives are reviewed locally. A model cannot supply text,
# labels, rendering instructions or mathematical parameters for a diagram.
METHODS = frozenset({"diagram", "example", "steps"})


def methods(problem: Problem) -> dict[str, tuple[str, str]]:
    if problem.kind == "recall":
        return {
            "first": (
                first_cue(problem),
                "Look at the fraction bar. Where can you see the number of equal parts in the whole?",
            ),
            "parts": (
                cues(problem)["parts"],
                "Imagine cutting one sheet into equal pieces. Which number would you use to count the pieces?",
            ),
            "mark": (
                cues(problem)["mark"],
                "Look at a single piece. Which number tells you how many parts there are in the whole sheet?",
            ),
            "diagram": (
                "Katso esimerkkisuikaleita. Missä kohtaa murtolukua kertoisit kaikkien osien määrän?",
                "Look at these sample strips. Where in a fraction would you put the total number of parts?",
            ),
            "example": (
                "Taita paperi yhtä suuriin osiin. Miten kertoisit kaverille, kuinka monta osaa paperissa on?",
                "Fold a sheet into equal parts. How would you tell a friend the number of parts?",
            ),
            "steps": (
                "Etsi murtoviiva. Katso sen ylä- ja alapuolelle. Kumpi paikka kertoo, kuinka moneen osaan kokonainen jaettiin?",
                "Find the fraction bar. Look above and below it. Where do you see how many parts the whole was divided into?",
            ),
        }
    if problem.template == "loaves":
        return {
            "first": (first_cue(problem), "What do you know about the size of each whole loaf?"),
            "parts": (
                cues(problem)["parts"],
                "Draw a very small loaf and a large loaf. What do you notice when you compare their pieces?",
            ),
            "mark": (
                cues(problem)["mark"],
                "Try swapping the loaf sizes. Does the order of the pieces stay the same?",
            ),
            "diagram": (
                "Kuvittele ensin kaksi samanpituista leipää. Entä jos toinen leipä onkin pidempi?",
                "Imagine two loaves of the same length first. What if one loaf is longer?",
            ),
            "example": (
                "Mieti sämpylää ja isoa limppua. Miten valitset niistä palan?",
                "Think of a roll and a large loaf. How would you take a piece of each?",
            ),
            "steps": (
                "Piirrä kaksi leipää. Jaa ne osiin. Muuta sitten toisen leivän kokoa ja vertaa uudelleen.",
                "Draw two loaves. Divide them into parts. Change the size of one loaf and compare again.",
            ),
        }
    fi = "Vertaa merkittyjä osuuksia." if problem.equal else "Vertaa yhtä palaa kummastakin."
    en = "Compare the marked portions." if problem.equal else "Compare one piece from each."
    return {
        "first": (
            first_cue(problem),
            "Take two equal-length strips. Divide each into equal parts using the numbers in the question. "
            + en,
        ),
        "parts": (
            cues(problem)["parts"],
            "Count all the equal parts in each strip. How many parts does each fraction ask you to select?"
            if problem.equal
            else "Count all the equal parts in each strip. Then compare a single piece.",
        ),
        "mark": (
            cues(problem)["mark"],
            "Mark the requested amount on each strip. Line up the ends of the strips.",
        ),
        "diagram": (
            "Suikaleet ovat yhtä pitkät. Etsi kuvasta kummankin murtoluvun osuus.",
            "The strips have equal length. Find the portion shown by each fraction.",
        ),
        "example": (
            "Leikkaa kaksi yhtä pitkää nauhaa osiin tehtävän lukujen mukaan. Laita valitsemasi palat vierekkäin.",
            "Cut two ribbons of equal length into pieces using the numbers in the question. Place your chosen pieces side by side.",
        ),
        "steps": (
            "1. Piirrä kaksi yhtä pitkää suikaletta. 2. Jaa ne yhtä suuriin osiin. Laske osat. 3. Merkitse pyydetyt osat. 4. "
            + fi,
            "1. Draw two equal-length strips. 2. Divide them and count the parts. 3. Mark the requested parts. 4. "
            + en,
        ),
    }


def diagram(problem: Problem) -> list[int]:
    if problem.kind == "recall":
        # A vocabulary hint uses other partitions, never the requested count.
        return [part for part in (2, 3, 4) if part != problem.left][:2]
    return [problem.left, problem.right]
