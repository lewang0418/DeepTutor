"""Stories 7.3 and 7.4. The approved fraction observation has a rolling evidence window."""

from datetime import timedelta

import pytest

from deeptutor.school_learning.domain.misconception import unit_fraction_observation


def error(event, number, **overrides):
    values = dict(
        kind="explain", misconception="larger_denominator", correct=False, reasoning=False
    )
    return event(number, **{**values, **overrides})


def observation(rows, clock):
    return unit_fraction_observation(rows, student_id="child", objective_id="halves", now=clock[0])


def test_days_one_three_six_translation_later_correction_and_168_hour_boundary(event, clock):
    start = clock[0]
    history = [error(event, 1)]
    assert observation(history, clock) is None
    clock[0] += timedelta(days=2)
    history.append(error(event, 2, translated=True))
    assert observation(history, clock) is None
    clock[0] += timedelta(days=3)
    history.append(error(event, 3, observed=True, teaching="no"))
    active = observation(history, clock)
    assert active.occurrences == [start, start + timedelta(days=2), start + timedelta(days=5)]
    assert active.corrected_at is None
    clock[0] += timedelta(hours=1)
    correction = event(
        4, kind="explain", correction_of="answer-3", problem_id="question-3", reasoning=True
    )
    history.append(correction)
    assert observation(history, clock).corrected_at == clock[0]
    clock[0] = start + timedelta(hours=168, microseconds=-1)
    assert observation(history, clock).corrected_at == correction.assessed_at
    clock[0] += timedelta(microseconds=1)
    assert observation(history, clock) is None


@pytest.mark.parametrize(
    "overrides",
    [
        {"helped": True},
        {"observed": True},
        {"observed": True, "teaching": "unsure"},
        {"observed": True, "teaching": "conflict"},
        {"observed": True, "teaching": "yes"},
        {"student_id": "sibling"},
        {"objective_id": "thirds"},
        {"problem_id": "question-2"},
        {"misconception": "different"},
        {"misconception": None},
        {"reasoning": None},
        {"reasoning": True},
        {"correct": None},
        {"correct": True},
        {"family": "equivalence"},
        {"kind": "recall"},
        {"correction_of": "answer-1"},
    ],
)
def test_excludes_nonqualifying_responses_and_conflicting_flags(event, clock, overrides):
    history = [error(event, 1), error(event, 2), error(event, 3, **overrides)]
    assert observation(history * 2, clock) is None


def test_repeated_problem_does_not_become_fresh_when_previous_response_leaves_window(event, clock):
    old = error(event, 1)
    clock[0] += timedelta(hours=168)
    rows = [old, error(event, 2), error(event, 3), error(event, 4, problem_id=old.problem_id)]
    assert observation(rows, clock) is None
    assert (
        observation([*rows, error(event, 5, assessed_at=clock[0] + timedelta(seconds=1))], clock)
        is None
    )


def test_only_later_independent_reasoning_counts_as_recovery(event, clock):
    base = [event(0, kind="explain", reasoning=True), *[error(event, x) for x in range(1, 4)]]
    clock[0] += timedelta(seconds=5)
    for excluded in (
        event(4, kind="recall", reasoning=True),
        event(5, kind="explain", reasoning=True, helped=True),
        event(6, kind="explain", reasoning=None),
        event(7, kind="explain", reasoning=True, observed=True),
        event(8, kind="explain", reasoning=True, problem_id="question-1"),
        event(9, kind="explain", reasoning=True, correction_of="answer-1", helped=True),
    ):
        assert observation([*base, excluded], clock).corrected_at is None
    fresh = event(10, kind="unfamiliar", reasoning=True, translated=True)
    assert observation([*base, fresh], clock).corrected_at == fresh.assessed_at


def test_three_comparable_explanations_must_have_the_same_difficulty(event, clock):
    rows = [error(event, 1), error(event, 2), error(event, 3, difficulty="simpler")]
    assert observation(rows, clock) is None
    clock[0] += timedelta(hours=1)
    rows.append(error(event, 4))
    assert observation(rows, clock).occurrences == [rows[i].assessed_at for i in (0, 1, 3)]
    clock[0] += timedelta(hours=1)
    rows.append(event(5, kind="explain", difficulty="simpler", reasoning=True))
    assert observation(rows, clock).corrected_at is None
    rows.extend([error(event, 6, difficulty="simpler"), error(event, 7, difficulty="simpler")])
    assert observation(rows, clock).occurrences == [rows[i].assessed_at for i in (2, 5, 6)]


def test_unknown_whole_sizes_do_not_prove_a_corrected_fraction_comparison(event, clock):
    rows = [error(event, i) for i in range(1, 4)]
    clock[0] += timedelta(minutes=5)
    rows.append(
        event(4, kind="unfamiliar", problem_id="unit_comparison-loaves-2-4", reasoning=True)
    )
    assert observation(rows, clock).corrected_at is None
    clock[0] += timedelta(minutes=5)
    rows.append(
        event(5, kind="unfamiliar", problem_id="unit_comparison-recipe-3-5", reasoning=True)
    )
    assert observation(rows, clock).corrected_at == clock[0]
