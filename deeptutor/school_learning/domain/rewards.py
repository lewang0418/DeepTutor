"""Educational recognition consumes validated school evidence in chronological order."""

from dataclasses import dataclass
from typing import Literal

from deeptutor.school_learning.domain.evidence import Evidence, first_responses
from deeptutor.school_learning.domain.mastery import evaluate

AwardKind = Literal["improvement", "correction"]


@dataclass(frozen=True)
class Award:
    kind: AwardKind
    attempt_id: str
    supported_by: str | None = None

    @property
    def xp(self) -> int:
        return 10 if self.kind == "improvement" else 0


def qualifying(history: list[Evidence]) -> dict[AwardKind, Award]:
    """The first supported-to-independent pair and first explained puzzle for one objective."""
    awards: dict[AwardKind, Award] = {}
    if not history:
        return awards
    scope = history[0]
    rows = [
        row
        for row in history
        if row.student_id == scope.student_id
        and row.assignment_id == scope.assignment_id
        and row.scope_version == scope.scope_version
        and row.objective_id == scope.objective_id
    ]
    initial_ids = {row.attempt_id for row in first_responses(rows)}
    originals: dict[str, Evidence] = {}
    supported: dict[tuple[str, str, str], str] = {}
    for row in rows:
        if row.correction_of is None:
            originals[row.attempt_id] = row
        else:
            original = originals.get(row.correction_of)
            if (
                not original
                or original.problem_id != row.problem_id
                or original.session_id != row.session_id
                or original.kind != row.kind
                or original.family != row.family
                or original.difficulty != row.difficulty
            ):
                continue
        if row.correct is not True:
            continue
        if row.kind == "error_puzzle":
            if row.reasoning is True:
                awards.setdefault("correction", Award("correction", row.attempt_id))
            continue
        if (
            "improvement" in awards
            or row.kind not in ("recall", "explain", "familiar", "unfamiliar")
            or (row.correction_of or row.attempt_id) not in initial_ids
        ):
            continue
        # A validated revision after a maths hint may supply the earlier
        # supported success. Only a fresh initial answer can earn XP.
        revised = row.correction_of is not None
        if revised and not row.helped:
            continue
        needs_reason = row.kind in ("explain", "unfamiliar") or (revised and row.kind == "familiar")
        if needs_reason and row.reasoning is not True:
            continue
        # A vocabulary recall and a mathematical comparison demand different work.
        task = "recall" if row.kind == "recall" else "application"
        comparable = (row.family, row.difficulty, task)
        if row.support == "assisted" or revised:
            supported.setdefault(comparable, row.attempt_id)
        elif row.independent_success and comparable in supported:
            awards["improvement"] = Award("improvement", row.attempt_id, supported[comparable])
    return awards


def recall_feedback(history: list[Evidence], submitted: Evidence, recall_days: int) -> str | None:
    """Celebrate the first confirmed check, never individual items in a five-problem set."""
    if submitted.kind not in ("early", "delayed") or submitted.correction_of is not None:
        return None

    def check(events: list[Evidence]):
        grade = evaluate(events, now=submitted.assessed_at, recall_days=recall_days)
        return grade.early if submitted.kind == "early" else grade.delayed

    result = check(history)
    if result.state != "met" or result.delay_seconds is None:
        return None
    before = check([fact for fact in history if fact.attempt_id != submitted.attempt_id])
    if before.state == "met":
        return None
    return f"recall:{result.delay_seconds // 86400}"
