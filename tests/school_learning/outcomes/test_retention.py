"""One irreversible expiry boundary for every academic and family projection."""

from datetime import timedelta
from types import SimpleNamespace

import pytest

from deeptutor.school_learning import mastery as retention
from deeptutor.school_learning import security
from deeptutor.school_learning.application import insights, lessons, mastery, rewards
from deeptutor.school_learning.contracts.mastery import SchoolTeachingMatch
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage import evidence


def test_restored_floor_applies_before_maintenance_in_every_projection(
    db, family, clock, monkeypatch
):
    stamp = clock[0]
    monkeypatch.setattr(lessons, "summary", lambda *args: (4, 6, stamp.isoformat()))
    monkeypatch.setattr(
        security,
        "child",
        lambda *args: SimpleNamespace(name="Emma", permissions=family.permissions),
    )

    def parent_report():
        return insights.report(db, "parent", "child")

    def sheet():
        return mastery.evaluation(db, "parent", "child")

    for index in (1, 2, 3):
        family.write(
            index,
            kind="explain",
            correct=False,
            reasoning=False,
            misconception="larger_denominator",
        )
    family.write(4, helped=True)
    family.write(5)
    family.write(6, observed=True)
    mastery.observe(db, "parent", "child", "assignment", enabled=True)
    clock[0] += timedelta(days=3)
    assert parent_report().observations
    assert sheet().responses and sheet().assignments[0].pending
    assert mastery.queue(db, "child").reviews
    assert rewards.achievements(db, "child").total_xp == 10

    # A previous shorter retention period expired these facts permanently.
    # A longer current preference must not expose the old backup's rows.
    family.floor = stamp
    assert not parent_report().observations
    assert not sheet().responses and not sheet().assignments[0].pending
    assert not mastery.claim_observed(db, "child", "assignment")
    with pytest.raises(SchoolError, match="RESOURCE_NOT_FOUND"):
        mastery.match(
            db, "parent", "child", SchoolTeachingMatch(attempt_id="answer-6", teaching="no")
        )
    assert not mastery.queue(db, "child").reviews
    assert not rewards.achievements(db, "child").awards
    assignment = mastery.progress(db, "child").assignments[0]
    assert assignment.completed == 0 and assignment.last_activity is None
    assert not assignment.assessed
    assert db.execute("SELECT COUNT(*) FROM school_evidence").fetchone()[0] == 6
    family.write(7)
    assert parent_report().progress.assignments[0].objectives[0].mastery.attempted == 1
    assert not rewards.achievements(db, "child").awards


def test_future_observation_and_activity_are_ignored_when_clock_moves_back(
    db, family, clock, monkeypatch
):
    stamp = clock[0]
    monkeypatch.setattr(lessons, "summary", lambda *args: (4, 6, stamp.isoformat()))
    mastery.observe(db, "parent", "child", "assignment", enabled=True)
    clock[0] -= timedelta(seconds=1)
    assert not mastery.evaluation(db, "parent", "child").assignments[0].pending
    assert not mastery.claim_observed(db, "child", "assignment")
    assignment = mastery.progress(db, "child").assignments[0]
    assert assignment.completed == 0 and assignment.last_activity is None
    clock[0] = stamp
    assert mastery.claim_observed(db, "child", "assignment")
    assert mastery.progress(db, "child").assignments[0].completed == 4


def test_expired_original_hides_dependent_correction_before_physical_deletion(db, family, clock):
    stamp = clock[0]
    family.write(1, correct=False, kind="error_puzzle")
    clock[0] += timedelta(days=1)
    family.write(
        2, correction_of="answer-1", problem_id="question-1", kind="error_puzzle", reasoning=True
    )
    assert mastery.progress(db, "child").assignments[0].objectives[0].mastery.corrections == 1
    clock[0] = stamp + timedelta(days=family.retention_days)
    projected = mastery.progress(db, "child")
    assert projected.assignments[0].objectives[0].mastery.corrections == 0
    assert not rewards.achievements(db, "child").awards
    retention.retire(db, "child", stamp)
    assert mastery.progress(db, "child") == projected


def test_reapplying_a_past_opt_out_keeps_the_sibling_and_allowed_categories(db, family, event):
    evidence.append(db, event("sibling", student_id="sibling"))
    mastery.observe(db, "parent", "child", "assignment", enabled=True)
    family.write(
        1, kind="explain", correct=False, reasoning=False, misconception="larger_denominator"
    )
    family.write(2, kind="error_puzzle", reasoning=True)
    for _ in range(2):
        retention.clear_reasoning(db, "child")
    assert not db.execute(
        "SELECT * FROM school_evidence WHERE misconception IS NOT NULL"
    ).fetchone()
    assert mastery.progress(db, "child").assignments[0].objectives[0].mastery.attempted == 2
    assert len(rewards.achievements(db, "child").awards) == 1
    for _ in range(2):
        retention.clear_progress(db, "child")
    assert not mastery.claim_observed(db, "child", "assignment")
    assert not rewards.achievements(db, "child").awards
    assert [row[0] for row in db.execute("SELECT student_id FROM school_evidence")] == ["sibling"]
    assert not db.execute("SELECT * FROM school_rewards").fetchone()
