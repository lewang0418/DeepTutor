"""Only a currently authorised parent can reconcile an observed session."""

from datetime import timedelta

from pydantic import ValidationError
import pytest

from deeptutor.school_learning.application import mastery
from deeptutor.school_learning.contracts.mastery import SchoolTeachingMatch
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage import evidence as store


def test_observe_only_next_session(db, family):
    assert not mastery.claim_observed(db, "child", "assignment")
    mastery.observe(db, "parent", "child", "assignment", enabled=True)
    view = mastery.evaluation(db, "parent", "child")
    assert view.assignments[0].pending
    assert mastery.claim_observed(db, "child", "assignment")
    assert not mastery.claim_observed(db, "child", "assignment")
    mastery.observe(db, "parent", "child", "assignment", enabled=True)
    family.permissions.clear()
    assert not mastery.claim_observed(db, "child", "assignment")
    with pytest.raises(SchoolError):
        mastery.observe(db, "parent", "child", "assignment", enabled=True)


def test_two_translated_answers_and_one_hinted_answer_are_matched_individually(db, family, clock):
    family.write(1, translated=True, observed=True)
    family.write(2, translated=True, observed=True)
    family.write(3, helped=True, observed=True)
    family.write(4, correction_of="answer-3", problem_id="question-3", observed=True)
    assert [
        f.support for f in store.history(db, "child", clock[0] - timedelta(microseconds=1))
    ] == ["unresolved", "unresolved", "assisted", "correction"]
    for _ in range(2):
        for number, flag in enumerate(("yes", "no", "no"), 1):
            mastery.match(
                db,
                "parent",
                "child",
                SchoolTeachingMatch(attempt_id=f"answer-{number}", teaching=flag),
            )
    facts = store.history(db, "child", clock[0] - timedelta(microseconds=1))
    assert [f.support for f in facts] == ["assisted", "independent", "assisted", "correction"]
    assert sum(f.independent_success for f in facts) == 1
    view = mastery.evaluation(db, "parent", "child")
    assert [m.attempt_id for m in view.responses] == ["answer-1", "answer-2", "answer-3"]
    assert all(r.label for r in view.responses)
    assert "correct" not in view.model_dump_json()
    mastery.match(db, "parent", "child", SchoolTeachingMatch(attempt_id="answer-2", teaching="yes"))
    assert (
        store.history(db, "child", clock[0] - timedelta(microseconds=1))[1].support == "unresolved"
    )


def test_reject_foreign_expired_unobserved_and_unpermitted_results(db, family, clock):
    family.write(1, observed=True)
    family.write(2)
    item = SchoolTeachingMatch(attempt_id="answer-1", teaching="yes")
    with pytest.raises(ValidationError):
        SchoolTeachingMatch(attempt_id="answer-1", teaching="yes", notes="not accepted")
    for user, child in (("parent", "sibling"), ("other", "child"), ("admin", "child")):
        with pytest.raises(SchoolError):
            mastery.match(db, user, child, item)
    with pytest.raises(SchoolError):
        mastery.match(db, "parent", "child", item.model_copy(update={"attempt_id": "answer-2"}))
    for prop in ("active", "progress"):
        setattr(family, prop, False)
        with pytest.raises(SchoolError):
            mastery.match(db, "parent", "child", item)
        setattr(family, prop, True)
    family.permissions.remove("manage_student_data")
    with pytest.raises(SchoolError):
        mastery.match(db, "parent", "child", item)
    family.permissions.add("manage_student_data")
    family.scope.scope_version += 1
    with pytest.raises(SchoolError):
        mastery.match(db, "parent", "child", item)
    family.scope.scope_version -= 1
    clock[0] += timedelta(days=31)
    with pytest.raises(SchoolError):
        mastery.match(db, "parent", "child", item)
    assert not mastery.evaluation(db, "parent", "child").responses
    assert not db.execute(
        "SELECT COUNT(*) FROM school_evidence WHERE teaching IS NOT NULL"
    ).fetchone()[0]


def test_opt_out_and_scope_checks_before_recording(db, family, clock):
    family.progress = False
    family.write(1)
    assert not store.history(db, "child", clock[0] - timedelta(microseconds=1))
    family.progress = True
    family.reasoning = False
    family.write(2, misconception="larger_denominator", correct=False)
    assert store.history(db, "child", clock[0] - timedelta(microseconds=1))[0].misconception is None
    with pytest.raises(SchoolError):
        family.write(3, objective_id="excluded")
    with pytest.raises(SchoolError):
        family.write(4, scope_version=2)
    assert len(store.history(db, "child", clock[0] - timedelta(microseconds=1))) == 1
