"""One real signed school workflow, with synthetic page material and a controlled clock."""

from contextlib import closing
from datetime import timedelta
import sqlite3
from uuid import uuid4

import pytest

from deeptutor.school_learning.application import lessons
from deeptutor.school_learning.storage import database
from tests.school_learning.assignment_fixtures import material, plan


def checked(response):
    assert response.status_code == 200, response.text
    return response.json()


def published(h, monkeypatch):
    h.grant("alex")
    student = h.ids["emma"]
    checked(
        h.as_user("admin").put(
            f"/admin/links/{h.ids['alex']}/{student}",
            json={
                "permissions": [
                    "view_reports",
                    "assign_materials",
                    "manage_student_data",
                    "manage_learning_time",
                    "manage_data_retention",
                ]
            },
        )
    )
    book = material(h, monkeypatch, start=42, end=43)
    parent = h.as_user("alex")
    configuration = {**plan(), "target": 5}
    draft = checked(
        parent.post(
            f"/students/{student}/assignments",
            json={"request_id": uuid4().hex, "book_id": book.book.book_id, "plan": configuration},
        )
    )
    route = f"/assignments/{draft['assignment_id']}"
    preview = checked(parent.post(route + "/preview", json={"version": draft["version"]}))
    checked(
        parent.post(
            route + "/publish",
            json={"version": preview["version"], "preview_id": preview["preview_id"]},
        )
    )
    return draft["assignment_id"]


def test_from_verified_assignment_to_reconciled_awards_and_level_five(
    household, clock, monkeypatch
):
    h = household
    monkeypatch.setattr(database, "now", lambda: clock[0])
    student = h.ids["emma"]
    assignment = published(h, monkeypatch)
    sheet = f"/students/{student}/evaluation"
    report = f"/students/{student}/insights"
    checked(h.as_user("alex").put(sheet + "/assignments/" + assignment, json={"enabled": True}))

    def aim():
        progress = checked(h.as_user("emma").get("/me/progress"))
        return progress["assignments"][0]["objectives"][0]

    def solve(kind):
        objective = aim()["objective_id"]
        url = f"/assignments/{assignment}/sessions"
        view = checked(h.as_user("emma").post(url, json={"objective_id": objective, "kind": kind}))
        session = "/sessions/" + view["session_id"]
        events = []
        for index in range(view["total"]):
            client = h.as_user("emma")
            task = view["exercise"]
            exercise = task["exercise_id"]
            with database.transaction(write=False) as db:
                # The controlled fixture reads a key internally. It is never in the browser DTO.
                problem = lessons.activity(db, student, exercise, active=False).problem
            response = {"answer": problem.key}
            if task["reason_required"]:
                response["reasoning"] = (
                    "Leivät voivat olla erikokoisia."
                    if problem.template == "loaves"
                    else "Kun sama kokonainen jaetaan useampaan yhtä suureen osaan, palat pienenevät."
                )
            if kind == "normal" and index < 2:
                checked(client.post(f"/exercises/{exercise}/translation"))
            request = {
                "submission_id": uuid4().hex,
                "revision": view["draft"]["revision"],
                "response": response,
            }
            target = f"/exercises/{exercise}/attempts"
            new = checked(client.post(target, json=request))
            events.extend(new["events"])
            again = checked(client.post(target, json=request))
            assert again["attempt_id"] == new["attempt_id"] and again["events"] == []
            assert new["correct"] and (not task["reason_required"] or new["reasoning"])
            if kind == "normal":
                observed = {
                    "attempt_id": new["attempt_id"],
                    "teaching": "yes" if index == 0 else "no",
                }
                checked(h.as_user("alex").put(sheet, json=observed))
                checked(h.as_user("alex").put(sheet, json=observed))
            if index < view["total"] - 1:
                view = checked(
                    h.as_user("emma").post(session + "/advance", json={"exercise_id": exercise})
                )
        finished = checked(h.as_user("emma").post(session + "/complete"))
        assert finished["completed"] == finished["total"]
        assert all(not result["events"] for result in finished["results"])
        return events

    assert solve("normal") == ["correction"]
    assessed = aim()["mastery"]
    assert assessed["assisted"] == 1 and assessed["recalls"] == 1 and assessed["level"] == 0
    awards = checked(h.as_user("emma").get("/me/achievements"))
    assert awards["total_xp"] == 10 and len(awards["awards"]) == 2
    assert not checked(h.as_user("lee").get("/me/achievements"))["awards"]
    for level in [1, 2, 2, 2, 2, 3, 3, 4]:
        assert solve("practice") == []
        assert aim()["mastery"]["level"] == level
    assert not checked(h.as_user("emma").get("/me/reviews"))["reviews"]
    clock[0] += timedelta(days=2)
    assert solve("early") == ["recall:2"]
    assert aim()["mastery"]["level"] == 4
    clock[0] += timedelta(days=5)
    assert solve("teach_back") == []
    assert solve("delayed") == ["recall:7"]
    objective = aim()
    assert objective["mastery"]["day_seven_hits"] == 5 and objective["mastery"]["level"] == 5
    assert not objective["mastery"]["due"]
    assert checked(h.as_user("emma").get("/me/achievements")) == awards
    overview = checked(h.as_user("alex").get(report))
    assert overview["progress"]["assignments"][0]["objectives"] == [objective]
    assert overview["progress"]["assignments"][0]["target_met"]


def test_verified_upgrade_never_leaves_partial_award_tables(tmp_path, monkeypatch):
    scripts = database.migrations()
    original = tuple((number, script) for number, script in scripts if number <= 6)
    latest = dict(scripts)[8]
    with closing(sqlite3.connect(tmp_path / "outcome-upgrade.db", isolation_level=None)) as db:
        db.execute("PRAGMA foreign_keys=ON")
        monkeypatch.setattr(database, "migrations", lambda: original)
        database.migrate(db)
        db.execute("INSERT INTO school_students(student_id) VALUES('child')")
        monkeypatch.setattr(database, "migrations", lambda: (*original, (8, latest + "\nINVALID;")))
        with pytest.raises(sqlite3.OperationalError):
            database.migrate(db, verified_upgrade=True)
        assert not db.execute(
            "SELECT name FROM sqlite_master WHERE name='school_rewards'"
        ).fetchall()
        assert db.execute("PRAGMA user_version").fetchone()[0] == 6
        monkeypatch.setattr(database, "migrations", lambda: (*original, (8, latest)))
        database.migrate(db, verified_upgrade=True)
        assert db.execute("PRAGMA user_version").fetchone()[0] == 8
        assert db.execute("SELECT student_id FROM school_students").fetchone()[0] == "child"
        assert not db.execute("PRAGMA foreign_key_check").fetchall()


def test_a_hinted_revision_only_earns_xp_on_the_new_independent_answer(
    household, clock, monkeypatch
):
    import asyncio

    from deeptutor.core.turn_request import TurnRequest
    from deeptutor.modules import catalog
    from deeptutor.runtime.coordination import MemoryCoordinator
    from deeptutor.school_learning.lessons.turns import LessonTurns

    monkeypatch.setattr(database, "now", lambda: clock[0])
    monkeypatch.setattr(catalog, "module_enabled", lambda *a: True)
    student = household.ids["emma"]
    assignment = published(household, monkeypatch)
    learner = household.as_user("emma")
    item = checked(learner.post(f"/assignments/{assignment}/sessions", json={}))
    session = "/sessions/" + item["session_id"]

    def current_problem():
        with database.transaction(write=False) as db:
            return lessons.activity(
                db, student, item["exercise"]["exercise_id"], active=False
            ).problem

    def send(answer, reason="", correcting=None):
        target = f"/exercises/{item['exercise']['exercise_id']}/attempts"
        body = {
            "submission_id": uuid4().hex,
            "revision": item["draft"]["revision"],
            "correction_of": correcting,
            "response": {"answer": answer, "reasoning": reason},
        }
        result = checked(learner.post(target, json=body))
        retry = checked(learner.post(target, json=body))
        assert retry["attempt_id"] == result["attempt_id"] and retry["events"] == []
        return result

    def advance():
        return checked(
            learner.post(
                session + "/advance", json={"exercise_id": item["exercise"]["exercise_id"]}
            )
        )

    async def hint():
        turns = LessonTurns(MemoryCoordinator(), lambda: student)
        request = TurnRequest(
            content="",
            capability="deep_question",
            session_id=item["session_id"],
            config={"school_exercise": item["exercise"]["exercise_id"], "action": "hint"},
            client_submission_id=uuid4().hex,
        )
        _, turn = await turns.start(request)
        events = [event async for event in turns.subscribe(turn["id"])]
        assert events[-1]["metadata"]["status"] == "completed"

    for _ in range(2):
        assert send(current_problem().key)["events"] == []
        item = advance()
    original = current_problem()
    first = send(f"1/{max(original.left, original.right)}", "Suurempi nimittäjä.")
    assert first["correct"] is False
    item = checked(learner.get(session))
    asyncio.run(hint())
    reason = "Kun sama kokonainen jaetaan useampaan yhtä suureen osaan, palat pienenevät."
    revised = send(original.key, reason, first["attempt_id"])
    assert revised["assisted"] and revised["reasoning"] and revised["next_step"] == "fresh"
    assert revised["events"] == [] and checked(learner.get("/me/achievements"))["total_xp"] == 0
    before = checked(learner.get("/me/progress"))["assignments"][0]["objectives"][0]["mastery"]
    assert before["independent_successes"] == 2 and before["corrections"] == 1
    item = advance()
    fresh = current_problem()
    assert fresh.problem_id != original.problem_id
    solo = send(fresh.key, reason)
    assert not solo["assisted"] and solo["events"] == ["improvement"]
    assert checked(learner.get("/me/achievements"))["total_xp"] == 10
