"""The pilot grants one evidence-backed improvement and one explained correction per goal."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import timedelta
import sqlite3
from threading import Barrier

import pytest

from deeptutor.school_learning import mastery as retention
from deeptutor.school_learning.application import mastery, rewards
from deeptutor.school_learning.contracts.mastery import SchoolTeachingMatch
from deeptutor.school_learning.domain.rewards import qualifying
from deeptutor.school_learning.storage import database
from deeptutor.school_learning.storage import rewards as ledger


def test_distinct_comparable_initial_answer_after_support_is_required(event):
    helped = event(1, helped=True)
    solo = event(2, translated=True)
    for excluded in (
        event(3, correct=None),
        event(4, correct=False),
        event(5, helped=True),
        event(6, problem_id=helped.problem_id),
        event(7, correction_of=helped.attempt_id),
        event(8, observed=True),
        event(9, observed=True, teaching="unsure"),
        event(10, observed=True, teaching="conflict"),
        event(11, family="equivalence"),
        event(12, difficulty="simpler"),
        event(13, objective_id="thirds"),
        event(14, student_id="sibling"),
        event(15, scope_version=2),
        event(16, kind="familiar"),
        event(17, kind="delayed", reasoning=True),
        event(18, kind="early", reasoning=True),
        event(19, kind="teach_back", reasoning=True),
    ):
        assert not qualifying([helped, excluded])
    assert not qualifying([solo, helped])
    assert not qualifying([event(3, correct=False, helped=True), solo])
    assert not qualifying([event(3, translated=True), solo])
    assert not qualifying([helped, event(3, correct=False), event(4, problem_id="question-3")])
    result = qualifying(
        [helped, solo, event(3, helped=True), event(4, observed=True, teaching="no")]
    )
    assert set(result) == {"improvement"}
    assert result["improvement"].attempt_id == solo.attempt_id
    assert result["improvement"].supported_by == helped.attempt_id
    assert result["improvement"].xp == 10


def test_validated_comparison_reasoning_and_badge_are_independent(event):
    support = event(1, kind="familiar", helped=True)
    assert not qualifying([support, event(2, kind="explain", reasoning=None)])
    assert not qualifying([support, event(2, kind="unfamiliar", reasoning=False)])
    assert set(qualifying([support, event(2, kind="explain", reasoning=True)])) == {"improvement"}
    puzzle = event(3, kind="error_puzzle", correct=False, reasoning=False)
    assert not qualifying([support, puzzle])
    assert not qualifying([event(4, kind="error_puzzle", correct=None, reasoning=True)])
    assert not qualifying([event(5, kind="error_puzzle", reasoning=None)])
    assert not qualifying(
        [support, event(6, kind="familiar", correction_of="answer-1", reasoning=True)]
    )
    justified = event(
        7,
        kind="error_puzzle",
        reasoning=True,
        correction_of="answer-3",
        problem_id=puzzle.problem_id,
    )
    awards = qualifying([support, puzzle, justified, event(8, kind="error_puzzle", reasoning=True)])
    assert set(awards) == {"correction"} and awards["correction"].xp == 0
    assert awards["correction"].attempt_id == justified.attempt_id
    assert not qualifying([justified])


def test_a_pending_or_conflicting_observation_cannot_supply_an_independent_improvement(db, family):
    def xp():
        return rewards.achievements(db, "child").total_xp

    def match(number, flag):
        mastery.match(
            db, "parent", "child", SchoolTeachingMatch(attempt_id=f"answer-{number}", teaching=flag)
        )

    family.write(1, translated=True, observed=True)
    family.write(2, translated=True, observed=True)
    assert xp() == 0
    match(1, "yes")
    assert xp() == 0
    match(2, "no")
    match(2, "no")
    assert xp() == 10
    match(2, "yes")
    assert xp() == 0
    family.write(3, observed=True)
    match(3, "unsure")
    assert xp() == 0
    assert family.write(4) == ["improvement"]
    assert xp() == 10


def test_badge_for_a_validated_correction_once_and_no_xp(db, family):
    family.write(1, kind="error_puzzle", correct=None)
    assert (
        family.write(
            2,
            kind="error_puzzle",
            problem_id="question-1",
            correction_of="answer-1",
            reasoning=None,
        )
        == []
    )
    accepted = dict(
        kind="error_puzzle", problem_id="question-1", correction_of="answer-1", reasoning=True
    )
    assert family.write(3, **accepted) == ["correction"]
    assert family.write(3, **accepted) == []
    assert family.write(4, kind="error_puzzle", reasoning=True) == []
    result = rewards.achievements(db, "child")
    assert len(result.awards) == 1 and result.total_xp == 0
    item = result.awards[0]
    assert item.kind == "correction" and item.goal == family.scope.objectives[0].goal
    assert "answer-" not in result.model_dump_json()


def test_simultaneous_lost_acknowledgements_restart_and_distinct_new_pair(
    database_file, db, family, event
):
    goal = family.scope.objectives[0]
    for objective in ("thirds", "quarters"):
        family.scope.objectives.append(goal.model_copy(update={"objective_id": objective}))
        family.write(objective + "1", objective_id=objective, helped=True)
        family.write(objective + "2", objective_id=objective)
    assert rewards.achievements(db, "child").total_xp == 20
    family.write(1, helped=True)
    db.commit()
    gate = Barrier(3)

    def send(number):
        with closing(sqlite3.connect(database_file)) as other:
            other.row_factory = sqlite3.Row
            other.execute("PRAGMA foreign_keys=ON")
            gate.wait(timeout=10)
            with other:
                other.execute("BEGIN IMMEDIATE")
                fact = event(number, translated=True).model_dump(
                    exclude={"assessed_at", "rubric_version", "teaching"}
                )
                return mastery.record_evidence(other, **fact)

    with ThreadPoolExecutor(max_workers=2) as pool:
        for inputs in ((2, 2), (3, 4)):
            responses = [pool.submit(send, i) for i in inputs]
            gate.wait(timeout=10)
            assert sum(
                response.result(timeout=10) == ["improvement"] for response in responses
            ) == int(inputs[0] == 2)

    with closing(sqlite3.connect(database_file)) as reopened:
        reopened.row_factory = sqlite3.Row
        assert rewards.achievements(reopened, "child").total_xp == 30
        assert (
            reopened.execute(
                "SELECT COUNT(*) FROM school_evidence WHERE attempt_id='answer-2'"
            ).fetchone()[0]
            == 1
        )
        assert (
            reopened.execute(
                "SELECT COUNT(*) FROM school_rewards WHERE objective_id='halves'"
            ).fetchone()[0]
            == 1
        )
        assert (
            reopened.execute(
                "SELECT COUNT(*) FROM school_rewards WHERE student_id='sibling'"
            ).fetchone()[0]
            == 0
        )
        assert (
            mastery.progress(reopened, "child").assignments[0].objectives[0].mastery.attempted == 4
        )
    family.write(5, helped=True)
    assert family.write(6) == []
    assert rewards.achievements(db, "child").total_xp == 30


def test_failed_award_commit_rolls_back_academic_attempt_and_accepts_retry(db, family, monkeypatch):
    family.write(1, helped=True)
    db.commit()
    save = ledger.reconcile

    def interrupted(*args, **kwargs):
        save(*args, **kwargs)
        raise sqlite3.OperationalError("delivery interrupted")

    with monkeypatch.context() as patch:
        patch.setattr(ledger, "reconcile", interrupted)
        with pytest.raises(sqlite3.OperationalError), db:
            family.write(2)
    assert rewards.achievements(db, "child").total_xp == 0
    assert db.execute("SELECT COUNT(*) FROM school_evidence").fetchone()[0] == 1
    with db:
        assert family.write(2) == ["improvement"]
    assert rewards.achievements(db, "child").total_xp == 10


def test_activity_and_achievements_never_influence_academic_evidence(db, family, clock):
    family.write(1, helped=True)
    assert family.write(2) == ["improvement"]
    assert family.write(3, kind="error_puzzle", reasoning=True) == ["correction"]
    family.write(4)
    family.stopped = True
    clock[0] += timedelta(days=14)
    projection = mastery.progress(db, "child")
    due = mastery.queue(db, "child")
    assert due.reviews[0].blocked
    assert projection.assignments[0].objectives[0].mastery.level == 1
    before = rewards.achievements(db, "child")
    assert before.total_xp == 10 and len(before.awards) == 2
    db.execute("DELETE FROM school_rewards WHERE student_id='child'")
    assert rewards.achievements(db, "child").total_xp == 0
    assert mastery.progress(db, "child") == projection
    assert mastery.queue(db, "child") == due


def test_expiry_withdrawal_and_parent_cleanup_remove_derived_achievements(db, family, clock):
    family.write(1, helped=True)
    clock[0] += timedelta(days=1)
    family.write(2)
    family.write(3, kind="error_puzzle", reasoning=True)
    family.active = False
    assert not rewards.achievements(db, "child").awards
    family.active = True
    assert rewards.achievements(db, "child").total_xp == 10
    family.scope.scope_version = 2
    assert not rewards.achievements(db, "child").awards
    family.scope.scope_version = 1
    clock[0] += timedelta(days=29)
    report = rewards.achievements(db, "child")
    assert report.total_xp == 0 and len(report.awards) == 1
    retention.retire(db, "child", clock[0] - timedelta(days=30))
    assert db.execute("SELECT COUNT(*) FROM school_rewards").fetchone()[0] == 1
    family.progress = False
    assert not rewards.achievements(db, "child").recording
    retention.retire(db, "child", clock[0] - timedelta(days=30))
    assert not db.execute("SELECT * FROM school_rewards").fetchall()
    assert not db.execute("PRAGMA foreign_key_check").fetchall()


@pytest.mark.parametrize("final_answer", [True, False])
def test_checked_recall_uses_actual_delay_without_creating_points(db, family, clock, final_answer):
    family.write(1)
    family.write(2)
    family.write(3, kind="explain", reasoning=True)
    for i in range(4, 8):
        family.write(i, kind="familiar")
    for i in (8, 9):
        family.write(i, kind="unfamiliar", reasoning=True)
    clock[0] += timedelta(days=3, hours=5)
    assert family.write(10, kind="early", reasoning=True) == ["recall:3"]
    assert family.write(10, kind="early", reasoning=True) == []
    assert family.write(11, kind="early", reasoning=True) == []
    clock[0] += timedelta(days=6)
    family.write(12, kind="teach_back", reasoning=True)
    for i in range(13, 17):
        assert family.write(i, kind="delayed", reasoning=True) == []
    assert family.write(17, kind="delayed", reasoning=True, correct=final_answer) == ["recall:9"]
    assert family.write(17, kind="delayed", reasoning=True, correct=final_answer) == []
    assert mastery.progress(db, "child").assignments[0].objectives[0].mastery.level == 5
    assert not rewards.achievements(db, "child").awards


def test_learner_only_achievement_routes(study_group, event):
    h = study_group.h
    for i in (1, 2):
        data = event(i, student_id=h.ids["emma"], helped=i == 1).model_dump(
            exclude={"assessed_at", "rubric_version", "teaching"}
        )
        with database.transaction() as connection:
            mastery.record_evidence(connection, **data)
    path = "/me/achievements"
    for name in ("alex", "admin", "kim"):
        assert h.as_user(name).get(path).status_code == 403
    result = h.as_user("emma").get(path)
    assert result.status_code == 200 and result.json()["total_xp"] == 10
    assert result.headers["cache-control"] == "private, no-store"
    assert h.as_user("lee").get(path).json()["awards"] == []
    assert h.as_user("lee").get(path + "?student=" + h.ids["emma"]).status_code == 400
    assert h.as_user("lee").put(path, json={"total_xp": 200}).status_code == 405
    assert h.as_user("emma").get(path).json()["total_xp"] == 10
    h.client.headers.pop("Authorization")
    assert h.client.get(path).status_code in (401, 403)


def test_rewound_clock_hides_future_awards_until_evidence_is_current(db, family, clock):
    previous = clock[0]
    family.write(1, helped=True)
    clock[0] += timedelta(days=1)
    family.write(2)
    assert rewards.achievements(db, "child").total_xp == 10
    clock[0] = previous
    assert not rewards.achievements(db, "child").awards
    assert mastery.progress(db, "child").assignments[0].objectives[0].mastery.attempted == 1
    assert family.write(3, helped=True) == []
    clock[0] += timedelta(days=1)
    assert rewards.achievements(db, "child").total_xp == 10


@pytest.mark.parametrize("maintenance", [False, True])
def test_recognition_after_all_previous_proofs_expire_is_independent_of_cleanup(
    db, family, clock, maintenance
):
    start = clock[0]
    family.write(1, helped=True)
    assert family.write(2) == ["improvement"]
    assert family.write(3, kind="error_puzzle", reasoning=True) == ["correction"]
    clock[0] += timedelta(days=family.retention_days)
    assert not rewards.achievements(db, "child").awards
    if maintenance:
        retention.retire(db, "child", start)
    assert family.write(4, helped=True) == []
    assert family.write(5) == ["improvement"]
    assert family.write(6, kind="error_puzzle", reasoning=True) == ["correction"]
    assert family.write(6, kind="error_puzzle", reasoning=True) == []
    assert family.write(7, kind="error_puzzle", reasoning=True) == []
    assert family.write(8) == []
    assert rewards.achievements(db, "child").total_xp == 10
    assert len(rewards.achievements(db, "child").awards) == 2


@pytest.mark.parametrize("later_trigger", [False, True])
def test_second_pair_and_badge_remain_visible_when_first_proof_expires(
    db, family, clock, later_trigger
):
    start = clock[0]
    family.write(1, helped=True)
    family.write(2, kind="error_puzzle", correct=False)
    if later_trigger:
        clock[0] += timedelta(days=2)
    assert family.write(3) == ["improvement"]
    assert family.write(
        4, kind="error_puzzle", correction_of="answer-2", problem_id="question-2", reasoning=True
    ) == ["correction"]
    clock[0] = start + timedelta(days=10)
    family.write(5, helped=True)
    assert family.write(6) == []
    assert family.write(7, kind="error_puzzle", reasoning=True) == []
    second = clock[0]
    clock[0] = start + timedelta(days=family.retention_days)
    projected = rewards.achievements(db, "child")
    assert projected.total_xp == 10
    assert {award.kind for award in projected.awards} == {"improvement", "correction"}
    assert all(award.earned_at == second for award in projected.awards)
    for _ in range(2):
        retention.retire(db, "child", start)
        assert rewards.achievements(db, "child") == projected
    records = db.execute("SELECT kind,attempt_id,supported_by FROM school_rewards ORDER BY kind")
    assert [tuple(row) for row in records] == [
        ("correction", "answer-7", None),
        ("improvement", "answer-6", "answer-5"),
    ]
    assert family.write(8, correct=False) == []
    assert family.write(9, kind="error_puzzle", reasoning=True) == []
    assert rewards.achievements(db, "child") == projected


def test_replacement_does_not_transfer_an_award_to_another_scope(db, family, event, clock):
    from deeptutor.school_learning.storage import evidence

    start = clock[0]
    family.write(1, helped=True)
    family.write(2)
    clock[0] += timedelta(days=5)
    family.scope.scope_version = 2
    for i in (3, 4):
        evidence.append(db, event(i, scope_version=2, helped=i == 3))
    clock[0] = start + timedelta(days=family.retention_days)
    assert not rewards.achievements(db, "child").awards
    retention.retire(db, "child", start)
    assert not db.execute("SELECT * FROM school_rewards").fetchone()


def test_only_a_verified_helped_correction_can_prepare_an_improvement(event):
    first = event(1, kind="explain", correct=False, reasoning=False)
    corrected = event(
        2,
        kind="explain",
        helped=True,
        reasoning=True,
        correction_of=first.attempt_id,
        problem_id=first.problem_id,
    )
    fresh = event(3, kind="explain", reasoning=True)
    assert not qualifying([first, corrected])
    assert not qualifying([corrected, fresh])
    assert not qualifying([first, fresh, corrected])
    assert not qualifying(
        [first, corrected, fresh.model_copy(update={"problem_id": first.problem_id})]
    )
    for change in (
        {"correct": None},
        {"correct": False},
        {"reasoning": None},
        {"reasoning": False},
        {"helped": False},
        {"helped": False, "translated": True},
        {"session_id": "other"},
        {"scope_version": 2},
        {"problem_id": "other"},
        {"difficulty": "simpler"},
        {"kind": "familiar"},
        {"family": "other"},
        {"correction_of": "unseen"},
    ):
        assert not qualifying([first, corrected.model_copy(update=change), fresh]), change
    improvement = qualifying([first, corrected, fresh])["improvement"]
    assert improvement.attempt_id == fresh.attempt_id
    assert improvement.supported_by == corrected.attempt_id
    assert improvement.xp == 10


def test_retain_another_proof_when_the_helped_revisions_original_expires(db, family, clock):
    start = clock[0]
    family.write(1, kind="familiar", correct=False)
    clock[0] += timedelta(days=1)
    assert (
        family.write(
            2,
            kind="familiar",
            problem_id="question-1",
            correction_of="answer-1",
            helped=True,
            reasoning=True,
        )
        == []
    )
    assert family.write(3, kind="familiar") == ["improvement"]
    assert family.write(4, kind="familiar", helped=True) == []
    assert family.write(5, kind="familiar") == []
    assert db.execute("SELECT supported_by FROM school_rewards").fetchone()[0] == "answer-2"
    clock[0] = start + timedelta(days=family.retention_days)
    assert rewards.achievements(db, "child").total_xp == 10
    retention.retire(db, "child", start)
    assert rewards.achievements(db, "child").total_xp == 10
    assert db.execute("SELECT supported_by FROM school_rewards").fetchone()[0] == "answer-4"
    assert not db.execute("PRAGMA foreign_key_check").fetchall()
