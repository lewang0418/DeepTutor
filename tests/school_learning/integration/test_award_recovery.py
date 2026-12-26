"""An offline upgrade settles only awards supported by retained school evidence."""

import pytest

from deeptutor.school_learning.domain.evidence import Evidence
from deeptutor.school_learning.security import privacy
from deeptutor.school_learning.storage import database, evidence
from tests.school_learning.integration.lesson_support import publish_lesson
from tests.school_learning.integration.test_observation_recovery import _recover, _snapshot


@pytest.mark.parametrize("clear", [False, True])
def test_pre_upgrade_work_has_a_stable_balance_on_the_first_read(
    household, monkeypatch, tmp_path, clear
):
    scripts = database.migrations()
    student = household.ids["emma"]
    with monkeypatch.context() as old:
        old.setattr(database, "migrations", lambda: tuple(x for x in scripts if x[0] <= 6))
        household.grant("alex")
        link = f"/admin/links/{household.ids['alex']}/{student}"
        permissions = [
            "assign_materials",
            "manage_learning_time",
            "view_reports",
            "manage_data_retention",
        ]
        assert household.as_user("admin").put(link, json={"permissions": permissions}).is_success
        path, assignment, _ = publish_lesson(household, monkeypatch)
        with database.transaction() as db:
            objective = db.execute(
                "SELECT objective_id FROM school_assignment_objectives WHERE assignment_id=?",
                (assignment["assignment_id"],),
            ).fetchone()[0]
            for i, kind in enumerate(("recall", "recall", "error_puzzle")):
                assert evidence.append(
                    db,
                    Evidence(
                        student_id=student,
                        assignment_id=assignment["assignment_id"],
                        objective_id=objective,
                        scope_version=assignment["scope_version"],
                        attempt_id=f"prior-{i}",
                        session_id="earlier",
                        problem_id=f"earlier-{i}",
                        kind=kind,
                        family="unit_comparison",
                        helped=i == 0,
                        translated=False,
                        label="",
                        correct=True,
                        reasoning=True if i == 2 else None,
                        assessed_at=database.now(),
                    ),
                )
        key = _snapshot(tmp_path, upgrade=True)
        if clear:
            with database.transaction() as db:
                # A later opt-out and opt-in are carried by the current recovery receipt.
                db.execute(
                    "INSERT INTO school_privacy_limits(student_id,category,marker) VALUES(?, 'progress', 'new')",
                    (student,),
                )
    report = _recover(tmp_path, monkeypatch, key, upgrade=True)
    assert report.version >= 8

    def read():
        result = household.as_user("emma").get("/me/achievements")
        assert result.is_success, result.text
        return result.json()

    actual = read()
    assert actual["total_xp"] == (0 if clear else 10)
    kinds = {item["kind"] for item in actual["awards"]}
    assert kinds == (set() if clear else {"improvement", "correction"})
    learner = household.as_user("emma")
    session = learner.post(path + "/sessions", json={}).json()
    response = learner.post(
        "/exercises/" + session["exercise"]["exercise_id"] + "/attempts",
        json={"submission_id": "unrelated", "revision": 0, "response": {"answer": "osoittaja"}},
    )
    assert response.is_success and response.json()["correct"] is False
    assert response.json()["events"] == []
    assert read() == actual
    with database.transaction() as db:
        privacy.cleanup(db, student)
    assert read() == actual
