"""Read-only school reports exercise household authority and concurrent submissions."""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import sqlite3
from threading import Barrier

from deeptutor.school_learning.application import assignment_service, mastery
from deeptutor.school_learning.storage import database, evidence


def url(h, student="emma"):
    return f"/students/{h.ids[student]}/insights"


def test_current_report_and_source_permissions_are_independent(study_group, event):
    h = study_group.h
    path = url(h)
    for name in ("kim", "admin", "lee", "emma"):
        assert h.as_user(name).get(path).status_code == 403
    client = h.as_user("alex")
    with database.transaction() as db:
        evidence.append(db, event(1, student_id=h.ids["emma"], helped=True))
    result = client.get(path)
    assert result.status_code == 200
    assert result.headers["Cache-Control"] == "private, no-store"
    assert result.json()["name"] == "emma"
    assert "answer-1" not in result.text and "Mikä on nimittäjä?" not in result.text
    report = result.json()
    assert report["can_edit"] and report["can_observe"]
    assert report["sources"] == [
        {
            "objective_id": "halves",
            "book_id": "book",
            "page_id": "p42",
            "printed": 42,
            "revision": 1,
        }
    ]
    assert report["observations"] == []
    work = report["progress"]["assignments"][0]
    assert work["assessed"] == 1 and work["last_activity"]
    grade = work["objectives"][0]["mastery"]
    assert grade["level"] == 0 and grade["assisted"] == 1 and grade["early"]["state"] == "untested"
    assert client.get(url(h, "lee")).json()["progress"]["assignments"][0]["assessed"] == 0
    assert client.get("/students/unrelated/insights").status_code == 403
    study_group.grant("emma", ["view_reports"])
    reduced = h.as_user("alex").get(path).json()
    assert not reduced["can_edit"] and not reduced["can_observe"] and not reduced["sources"]
    assert "p42" not in str(reduced)
    study_group.grant("emma", ["assign_materials"])
    assert h.as_user("alex").get(path).status_code == 403
    assert h.as_user("alex").get(url(h, "lee")).status_code == 200
    study_group.grant("emma", [])
    assert h.as_user("alex").get(path).status_code == 403
    h.client.headers.pop("Authorization")
    assert h.client.get(path).status_code in (401, 403)


def test_ungraded_activity_does_not_count_as_an_assessed_objective(study_group, event, clock):
    h = study_group.h
    for i, correct in enumerate((None, True, None), 1):
        clock[0] += timedelta(seconds=1)
        with database.transaction() as db:
            evidence.append(db, event(i, student_id=h.ids["emma"], correct=correct))
        family = h.as_user("alex").get(url(h)).json()["progress"]["assignments"][0]
        learner = h.as_user("emma").get("/me/progress").json()["assignments"][0]
        assert family == learner
        goal = family["objectives"][0]
        assert family["last_activity"] == goal["mastery"]["latest"]["assessed_at"]
        assert goal["mastery"]["latest"]["correct"] is correct
        assert family["assessed"] == goal["mastery"]["attempted"] == int(i > 1)
        assert family["untested"] == ([goal["goal"]] if i == 1 else [])


def test_one_failed_projection_cannot_replace_the_other_child(study_group, monkeypatch):
    h = study_group.h
    original = assignment_service.assigned_scopes

    def fail_one(db, student_id):
        if student_id == h.ids["emma"]:
            raise sqlite3.OperationalError("sensitive source unavailable")
        return original(db, student_id)

    monkeypatch.setattr(assignment_service, "assigned_scopes", fail_one)
    client = h.as_user("alex")
    failure = client.get(url(h))
    assert failure.status_code == 503 and "sensitive" not in failure.text
    assert client.get(url(h, "lee")).json()["student_id"] == h.ids["lee"]
    monkeypatch.setattr(assignment_service, "assigned_scopes", original)
    assert client.get(url(h)).json()["student_id"] == h.ids["emma"]


def test_qualifying_flag_clears_on_scope_history_or_retention_change(study_group, event, clock):
    h = study_group.h
    student = h.ids["emma"]
    client = h.as_user("alex")

    def report():
        return client.get(url(h)).json()

    for i, days in enumerate((0, 2, 3), 1):
        clock[0] += timedelta(days=days)
        with database.transaction() as db:
            evidence.append(
                db,
                event(
                    i,
                    student_id=student,
                    kind="explain",
                    correct=False,
                    reasoning=False,
                    misconception="larger_denominator",
                ),
            )
        assert len(report()["observations"]) == int(i == 3)
    observation = report()["observations"][0]
    assert observation["objective_id"] == "halves"
    assert observation["assignment_id"] == "assignment"
    assert len(observation["occurrences"]) == 3
    assert not client.get(url(h, "lee")).json()["observations"]
    scope = study_group.scopes[student]
    scope.scope_version = 2
    assert report()["observations"] == []
    scope.scope_version = 1
    with database.transaction() as db:
        db.execute(
            """UPDATE school_students SET controls='{"reasoning":false}' WHERE student_id=?""",
            (student,),
        )
    assert report()["observations"] == []
    assert report()["progress"]["assignments"][0]["assessed"] == 1
    grade = report()["progress"]["assignments"][0]["objectives"][0]["mastery"]
    assert grade["latest"]["reasoning"] is None
    assert all(r["reasoning"] is None for r in grade["results"])
    with database.transaction() as db:
        db.execute(
            """UPDATE school_students SET controls='{"progress":false}' WHERE student_id=?""",
            (student,),
        )
    assert not report()["progress"]["recording"]
    assert not report()["can_observe"] and report()["observations"] == []
    with database.transaction() as db:
        db.execute(
            """UPDATE school_students SET controls='{"retention_days":5}' WHERE student_id=?""",
            (student,),
        )
    assert report()["observations"] == []
    with database.transaction() as db:
        db.execute("""UPDATE school_students SET controls='{}' WHERE student_id=?""", (student,))
        db.execute("DELETE FROM school_evidence WHERE attempt_id='answer-1'")
    assert report()["observations"] == []
    del study_group.scopes[student]
    assert not report()["progress"]["assignments"] and not report()["sources"]


def test_two_writers_and_parent_report_results_stay_exactly_once_and_separate(study_group, event):
    h = study_group.h
    gate = Barrier(3)
    readers = h.as_user("alex")

    def write(name):
        student = h.ids[name]
        scope = study_group.scopes[student]
        gate.wait(timeout=10)
        for i in range(8):
            row = event(
                f"{name}-{i}",
                student_id=student,
                assignment_id=scope.assignment_id,
                objective_id=scope.objectives[0].objective_id,
                correct=name == "emma",
            )
            data = row.model_dump(exclude={"assessed_at", "rubric_version", "teaching"})
            for _ in range(2):
                with database.transaction() as db:
                    mastery.record_evidence(db, **data)

    def verify(name):
        data = readers.get(url(h, name)).json()
        assert data["student_id"] == h.ids[name]
        grade = data["progress"]["assignments"][0]["objectives"][0]["mastery"]
        assert grade["correct"] == (grade["attempted"] if name == "emma" else 0)
        return grade["attempted"]

    with ThreadPoolExecutor(max_workers=2) as pool:
        writes = [pool.submit(write, name) for name in ("emma", "lee")]
        gate.wait(timeout=10)
        for name in ("emma", "lee"):
            assert 0 <= verify(name) <= 8
        for future in writes:
            future.result(timeout=10)
        assert verify("emma") == verify("lee") == 8


def test_verified_regions_share_one_source_link_per_goal_and_page(study_group):
    h = study_group.h
    scope = study_group.scopes[h.ids["emma"]]
    scope.objectives.append(scope.objectives[0].model_copy(update={"objective_id": "quarters"}))
    first = scope.sources[0]
    scope.sources.extend(
        [
            first.model_copy(
                update={"text": "Another approved region", "objective_ids": ["halves", "quarters"]}
            ),
            first.model_copy(update={"page_id": "p43", "printed": 43, "revision": 3}),
            first.model_copy(update={"page_id": "p44", "printed": 44, "objective_ids": ["other"]}),
        ]
    )
    report = h.as_user("alex").get(url(h)).json()
    assert report["sources"] == [
        {
            "objective_id": "halves",
            "book_id": "book",
            "page_id": "p42",
            "printed": 42,
            "revision": 1,
        },
        {
            "objective_id": "halves",
            "book_id": "book",
            "page_id": "p43",
            "printed": 43,
            "revision": 3,
        },
        {
            "objective_id": "quarters",
            "book_id": "book",
            "page_id": "p42",
            "printed": 42,
            "revision": 1,
        },
    ]
    study_group.grant("emma", ["view_reports"])
    assert h.as_user("alex").get(url(h)).json()["sources"] == []
