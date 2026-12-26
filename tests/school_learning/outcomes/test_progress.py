"""One scope-aware progress projection for the learner and family."""

from datetime import timedelta

import pytest

from deeptutor.school_learning import mastery as retention
from deeptutor.school_learning.application import mastery
from deeptutor.school_learning.errors import SchoolError


def test_three_goals_report_two_assessed_and_one_untested(db, family):
    base = family.scope.objectives[0]
    base.target = 1
    family.scope.objectives.extend(
        [
            base.model_copy(update={"objective_id": "thirds", "goal": "Kolmasosat"}),
            base.model_copy(update={"objective_id": "quarters", "goal": "Neljäsosat"}),
        ]
    )
    family.write(1)
    family.write(2, objective_id="thirds", helped=True)
    view = mastery.progress(db, "child").assignments[0]
    assert view.assessed == 2
    assert view.untested == ["Neljäsosat"]
    assert view.completed == 2 and view.total == 6
    assert not view.target_met
    assert view.objectives[1].mastery.assisted == 1
    assert view.objectives[1].mastery.early.state == "untested"
    assert view.objectives[1].mastery.level == 0
    assert view.objectives[2].mastery.latest is None
    for goal in family.scope.objectives:
        for index in (3, 4):
            family.write(f"{goal.objective_id}-{index}", objective_id=goal.objective_id)
    view = mastery.progress(db, "child").assignments[0]
    assert view.target_met
    assert not view.untested
    family.scope.objectives.pop()
    with pytest.raises(SchoolError):
        mastery.require_review(db, "child", "assignment", "quarters", "practice")


def test_review_only_when_due_and_permitted_after_restart(db, family, clock):
    def requested(kind):
        return mastery.require_review(db, "child", "assignment", "halves", kind)

    assert requested("practice") == "recall"
    family.write(1)
    family.write(2)
    assert requested("practice") == "explain"
    for kind in ("early", "teach_back", "delayed", "unfamiliar"):
        with pytest.raises(SchoolError):
            requested(kind)
    assert not mastery.queue(db, "child").reviews
    clock[0] += timedelta(days=2)
    assert requested("early") == "early"
    view = mastery.queue(db, "child")
    assert len(view.reviews) == 1
    assert not view.reviews[0].blocked
    assert view == mastery.queue(db, "child")
    family.stopped = True
    assert mastery.queue(db, "child").reviews[0].blocked
    with pytest.raises(SchoolError):
        requested("early")
    family.stopped = False
    family.write(3, kind="early", reasoning=True)
    assert not mastery.queue(db, "child").reviews
    with pytest.raises(SchoolError):
        requested("early")
    family.active = False
    assert not mastery.progress(db, "child").assignments
    with pytest.raises(SchoolError):
        requested("practice")


def test_expiry_and_deletion_recompute_academic_projection_immediately(db, family, clock):
    family.write(1)
    family.write(2)

    def grade():
        return mastery.progress(db, "child").assignments[0].objectives[0].mastery

    assert grade().level == 1
    family.progress = False
    assert not mastery.progress(db, "child").recording
    assert grade().level == 0
    assert not mastery.queue(db, "child").reviews
    with pytest.raises(SchoolError):
        mastery.require_review(db, "child", "assignment", "halves", "practice")
    family.progress = True
    family.scope.scope_version += 1
    assert grade().attempted == 0
    family.scope.scope_version -= 1
    clock[0] += timedelta(days=30)
    assert grade().attempted == 0
    assert grade().level == 0
    retention.retire(db, "child", clock[0])
    assert not db.execute("SELECT COUNT(*) FROM school_evidence").fetchone()[0]
    family.write(3)
    assert grade().attempted == 1
    retention.retire(db, "child", clock[0] + timedelta(seconds=1))
    assert grade().attempted == 0


def test_disabled_storage_and_supporting_data_expiry_are_final(db, family, clock):
    family.write(1, correct=False, reasoning=False, misconception="larger_denominator")
    family.reasoning = False
    retention.retire(db, "child", clock[0] - timedelta(days=30))
    family.write(3, correct=False, reasoning=False, misconception="larger_denominator")
    family.reasoning = True
    assert db.execute("SELECT misconception FROM school_evidence").fetchone()[0] is None
    assert not db.execute(
        "SELECT * FROM school_evidence WHERE reasoning IS NOT NULL OR misconception IS NOT NULL"
    ).fetchall()
    mastery.observe(db, "parent", "child", "assignment", enabled=True)
    family.progress = False
    retention.retire(db, "child", clock[0] - timedelta(days=30))
    family.progress = True
    assert not mastery.claim_observed(db, "child", "assignment")
    assert mastery.progress(db, "child").assignments[0].assessed == 0
    # Finishing an already-open correction is still possible after an opt-out.
    assert family.write(2, correction_of="answer-1", problem_id="question-1") == []
    assert not db.execute("SELECT * FROM school_evidence").fetchall()


def test_correcting_an_error_opens_a_fresh_chance_even_after_target(db, family):
    family.scope.objectives[0].target = 1
    family.write(1)
    family.write(2)
    family.write(3, kind="familiar", correct=False)
    family.write(4, kind="familiar", correction_of="answer-3", problem_id="question-3")
    result = mastery.progress(db, "child").assignments[0].objectives[0]
    assert result.mastery.level == 1
    assert result.mastery.corrections == 1
    assert result.needs_practice
    assert result.mastery.practice_kind == "explain"
