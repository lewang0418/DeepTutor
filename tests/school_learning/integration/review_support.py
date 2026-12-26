"""Signed household, real exercises and a controlled clock for scheduled assessments."""

from uuid import uuid4

from deeptutor.school_learning.application import lessons
from deeptutor.school_learning.storage import database
from tests.school_learning.integration.lesson_support import publish_lesson


def _json(response):
    assert response.is_success, response.text
    return response.json()


def submission(family, view, *, reasoning=None):
    """Use the server's private key only inside the synthetic test harness."""
    exercise = view["exercise"]["exercise_id"]
    with database.transaction(write=False) as db:
        problem = lessons.activity(db, family.ids["emma"], exercise, active=False).problem
    if reasoning is None:
        reasoning = ""
        if problem.reason_required:
            reasoning = (
                "Leivät voivat olla erikokoisia."
                if problem.template == "loaves"
                else "Kun sama kokonainen jaetaan useampaan yhtä suureen osaan, palat pienenevät."
            )
    return {
        "submission_id": uuid4().hex,
        "revision": view["draft"]["revision"],
        "response": {"answer": problem.key, "reasoning": reasoning},
    }


def answer(family, view, *, reasoning=None):
    exercise = view["exercise"]["exercise_id"]
    response = family.as_user("emma").post(
        f"/exercises/{exercise}/attempts", json=submission(family, view, reasoning=reasoning)
    )
    return _json(response)


def level_four(family, monkeypatch, clock, observed=False):
    """Complete a normal lesson and all remaining Level 4 prerequisites via signed routes."""
    monkeypatch.setattr(database, "now", lambda: clock[0])
    path, _, _ = publish_lesson(family, monkeypatch)
    sheet = f"/students/{family.ids['emma']}/evaluation"
    if observed:
        _json(family.as_user("alex").put(sheet + path, json={"enabled": True}))
    learner = family.as_user("emma")
    item = _json(learner.post(path + "/sessions", json={}))
    session = "/sessions/" + item["session_id"]
    answers = []
    for index in range(item["total"]):
        if index:
            item = _json(
                learner.post(
                    session + "/advance",
                    json={
                        "exercise_id": item["exercise"]["exercise_id"],
                    },
                )
            )
        result = answer(family, item)
        assert result["correct"] and not result["assisted"]
        answers.append(result["attempt_id"])
    assert _json(learner.post(session + "/complete"))["status"] == "completed"
    if observed:
        parent = family.as_user("alex")
        for attempt_id in answers:
            _json(parent.put(sheet, json={"attempt_id": attempt_id, "teaching": "no"}))
    learner = family.as_user("emma")
    for _ in range(5):
        item = _json(learner.post(path + "/sessions", json={"kind": "practice"}))
        assert answer(family, item)["correct"]
        assert (
            _json(learner.post(f"/sessions/{item['session_id']}/complete"))["status"] == "completed"
        )
    goals = _json(learner.get("/me/progress"))["assignments"][0]["objectives"]
    assert goals[0]["mastery"]["level"] == 4
    return path, answers[0]
