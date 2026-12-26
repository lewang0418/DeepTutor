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
    return "Kuvittele kaksi yhtä pitkää paperisuikaletta. Miten voit jakaa ne yhtä suuriin osiin?"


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
