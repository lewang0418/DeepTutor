"""Immutable, scoped assessment facts. There is deliberately no reward or self-report input."""

from collections.abc import Iterable
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict

RUBRIC_VERSION = 1
ProblemKind = Literal[
    "recall", "explain", "familiar", "unfamiliar", "teach_back", "early", "delayed", "error_puzzle"
]
TeachingFlag = Literal["yes", "no", "unsure"]
TeachingRecord = Literal["yes", "no", "unsure", "conflict"]
Support = Literal["independent", "assisted", "unresolved", "correction"]


class Evidence(BaseModel):
    """Only trusted, assessed lesson events enter the school rubric."""

    model_config = ConfigDict(frozen=True, extra="forbid")
    attempt_id: str
    student_id: str
    assignment_id: str
    scope_version: int
    objective_id: str
    session_id: str
    problem_id: str
    assessed_at: AwareDatetime
    rubric_version: Literal[1] = 1
    kind: ProblemKind
    family: str = "fractions"
    difficulty: str = "standard"
    label: str
    correct: bool | None
    reasoning: bool | None
    translated: bool
    helped: bool
    observed: bool = False
    teaching: TeachingRecord | None = None
    misconception: str | None = None
    correction_of: str | None = None

    @property
    def support(self) -> Support:
        if self.correction_of is not None:
            return "correction"
        if self.helped or self.teaching == "yes":
            return "assisted"
        if self.observed and self.teaching != "no":
            return "unresolved"
        return "independent"

    @property
    def independent_success(self) -> bool:
        return self.correct is True and self.support == "independent"


def reconcile(before: TeachingRecord | None, flag: TeachingFlag) -> TeachingRecord:
    """Contradictory matches cannot establish independent work."""
    return flag if before is None or before == flag else "conflict"


def first_responses(history: Iterable[Evidence]) -> list[Evidence]:
    """The first presentation of a distinct problem counts, even if a retry did better."""
    seen: set[str] = set()
    first: list[Evidence] = []
    for item in history:
        if item.correction_of is not None or item.problem_id in seen:
            continue
        seen.add(item.problem_id)
        first.append(item)
    return first
