"""Stories 6.1 and 6.7. Reconcile only the prior assistance known at submission."""

from datetime import datetime, timedelta, timezone

import pytest

from deeptutor.school_learning.domain.evidence import Evidence, first_responses, reconcile


def fact(number=1, **overrides):
    args = dict(
        attempt_id=f"answer-{number}",
        student_id="child",
        assignment_id="assignment",
        scope_version=1,
        objective_id="halves",
        session_id="session",
        problem_id=f"question-{number}",
        assessed_at=datetime(2026, 11, 1, tzinfo=timezone.utc),
        kind="recall",
        correct=True,
        reasoning=None,
        translated=False,
        helped=False,
        label="Mikä on nimittäjä?",
    )
    return Evidence(**{**args, **overrides})


@pytest.mark.parametrize(
    ("teaching", "helped", "expected"),
    [
        ("yes", False, "assisted"),
        ("no", False, "independent"),
        (None, False, "unresolved"),
        ("unsure", False, "unresolved"),
        ("conflict", False, "unresolved"),
        ("no", True, "assisted"),
        (None, True, "assisted"),
    ],
)
def test_observed_help(teaching, helped, expected):
    assert (
        fact(observed=True, teaching=teaching, helped=helped, translated=True).support == expected
    )


def test_reconciliation_is_idempotent_and_never_resolves_conflicts_by_last_write():
    assert reconcile(None, "yes") == reconcile("yes", "yes") == "yes"
    assert reconcile(None, "unsure") == "unsure"
    assert reconcile("no", "yes") == reconcile("yes", "no") == "conflict"
    assert reconcile("conflict", "no") == "conflict"


def test_repeated_prompt_and_correction_are_not_new_initial_answers():
    initial = fact(1, correct=False, translated=True)
    correction = fact(2, correction_of=initial.attempt_id, problem_id=initial.problem_id)
    repeated = fact(3, problem_id=initial.problem_id)
    fresh = fact(4, helped=True)
    assert first_responses([initial, initial, correction, repeated, fresh]) == [initial, fresh]
    assert initial.support == "independent"
    assert correction.support == "correction"
    assert not correction.independent_success
    assert not fresh.independent_success
    assert fact(translated=True).independent_success
    assert not fact(correct=None).independent_success


def test_evidence_storage_retention_and_duplicate_prevention(db, event, clock):
    from deeptutor.school_learning.storage import evidence as store

    first = event(1, correct=False, observed=True)
    assert store.append(db, first)
    assert not store.append(db, first)
    assert store.append(db, event(2, correction_of=first.attempt_id, problem_id=first.problem_id))
    peer = event(3, student_id="sibling")
    assert store.append(db, peer)
    assert store.history(db, "child", clock[0] - timedelta(microseconds=1))[0] == first
    assert len(store.history(db, "child", clock[0] - timedelta(microseconds=1))) == 2
    assert store.history(db, "sibling", clock[0] - timedelta(microseconds=1)) == [peer]
    boundary = clock[0] + timedelta(days=1)
    recent = event(4, assessed_at=boundary + timedelta(microseconds=1))
    assert store.append(db, event(5, assessed_at=boundary))
    store.append(db, recent)
    assert store.history(db, "child", boundary) == [recent]
    store.retire(db, "child", boundary)
    store.retire(db, "child", boundary)
    assert store.history(db, "child", clock[0] - timedelta(microseconds=1)) == [recent]
    db.execute("DELETE FROM school_students WHERE student_id='child'")
    assert store.history(db, "child", clock[0] - timedelta(microseconds=1)) == []
    assert store.history(db, "sibling", clock[0] - timedelta(microseconds=1)) == [peer]
    assert not db.execute("PRAGMA foreign_key_check").fetchall()


def test_observation_request_can_only_be_used_once(db, clock):
    from deeptutor.school_learning.storage import evidence as store

    store.request_observation(db, "child", "assignment", 1, "parent", clock[0])
    store.request_observation(db, "child", "assignment", 1, "parent", clock[0])
    assert store.observers(db, "sibling", clock[0], clock[0]) == {}
    assert store.observers(db, "child", clock[0] - timedelta(microseconds=1), clock[0]) == {
        ("assignment", 1): "parent"
    }
    store.cancel_observation(db, "child", "assignment")
    assert store.observers(db, "child", clock[0] - timedelta(microseconds=1), clock[0]) == {}
