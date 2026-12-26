"""One reviewed Grade 4 observation, without learner labels or an inferred diagnosis."""

from dataclasses import dataclass
from datetime import datetime, timedelta

from deeptutor.school_learning.domain.evidence import Evidence, first_responses


@dataclass(frozen=True)
class FractionObservation:
    occurrences: list[datetime]
    corrected_at: datetime | None


def unit_fraction_observation(
    history: list[Evidence], *, student_id: str, objective_id: str, now: datetime
) -> FractionObservation | None:
    """Three independent explanations in (now - 168h, now], deduplicated before windowing."""
    events = [
        item
        for item in history
        if item.student_id == student_id
        and item.objective_id == objective_id
        and item.assessed_at <= now
    ]
    first_ids = {row.attempt_id for row in first_responses(events)}
    since = now - timedelta(hours=168)
    by_difficulty: dict[str, dict[str, Evidence]] = {}
    corrections: dict[str, datetime] = {}
    latest: str | None = None
    for row in events:
        if (
            row.assessed_at <= since
            or row.family != "unit_comparison"
            or row.kind == "recall"
            # The loaves question checks whether the wholes are comparable.
            or row.problem_id.startswith("unit_comparison-loaves-")
        ):
            continue
        mistakes = by_difficulty.setdefault(row.difficulty, {})
        if row.attempt_id in first_ids and row.support == "independent":
            if (
                row.misconception == "larger_denominator"
                and row.correct is False
                and row.reasoning is False
            ):
                mistakes[row.attempt_id] = row
                if len(mistakes) >= 3:
                    latest = row.difficulty
            elif len(mistakes) >= 3 and row.correct is True and row.reasoning is True:
                corrections[row.difficulty] = row.assessed_at
        elif row.correction_of in mistakes and len(mistakes) >= 3:
            # The pilot sheet only confirms teaching before first responses.
            # An observed correction cannot prove independence on its own.
            original = mistakes[row.correction_of]
            if (
                row.problem_id == original.problem_id
                and not row.helped
                and not row.observed
                and row.correct is True
                and row.reasoning is True
            ):
                corrections[row.difficulty] = row.assessed_at
    if latest is None:
        return None
    # Show one activity per objective, based on the most recent qualifying group.
    return FractionObservation(
        [row.assessed_at for row in by_difficulty[latest].values()], corrections.get(latest)
    )
