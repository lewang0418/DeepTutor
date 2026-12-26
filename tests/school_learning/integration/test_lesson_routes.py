"""Authenticated school HTTP transport, scope rechecks and private failures."""

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from deeptutor.api.routers.school_learning import dependencies, lessons
from tests.school_learning.integration.lesson_support import lesson_database  # noqa: F401


@pytest.fixture
def lesson_client(lesson_db, monkeypatch):
    monkeypatch.setattr(dependencies.catalog, "module_enabled", lambda *a: True)
    app = FastAPI()
    app.include_router(lessons.router, prefix="/api/school")
    app.dependency_overrides[dependencies.learner_id] = lambda: "emma"
    with TestClient(app, base_url="https://testserver/api/school/") as client:
        yield client


def test_http_session_lifecycle(lesson_db, lesson_client):
    client = lesson_client
    start = client.post("assignments/fractions/sessions", json={})
    assert start.status_code == 200
    assert "no-store" in start.headers["cache-control"]
    session_id = start.json()["session_id"]
    path = f"sessions/{session_id}"
    assert client.get(path).json() == start.json()
    exercise_id = start.json()["exercise"]["exercise_id"]
    assert client.get(f"{path}/exercise").json()["exercise_id"] == exercise_id
    assert client.post(f"exercises/{exercise_id}/translation").json()["translated"]
    saved = client.put(
        f"{path}/draft",
        json={"exercise_id": exercise_id, "response": {"answer": "nimittäjä"}, "revision": 0},
    )
    assert saved.json()["revision"] == 1
    data = {"submission_id": "typed", "revision": 1, "response": {"answer": "nimittäjä"}}
    outcome = client.post(f"exercises/{exercise_id}/attempts", json=data).json()
    assert outcome["correct"] and outcome["translated"]
    assert client.get("attempts/" + outcome["attempt_id"]).json() == outcome
    next_question = client.post(f"{path}/advance", json={"exercise_id": exercise_id}).json()
    assert next_question["exercise"]["exercise_id"] != exercise_id
    assert client.post(f"{path}/complete").json()["status"] == "summary"


def test_restricted_http_input_and_no_validation_reflection(lesson_db, lesson_client):
    client = lesson_client
    response = client.post("assignments/fractions/sessions", json={"student_id": "private-name"})
    assert response.status_code == 422
    assert "private-name" not in response.text
    assert "no-store" in response.headers["cache-control"]
    view = client.post("assignments/fractions/sessions", json={}).json()
    url = "sessions/" + view["session_id"]
    client.app.dependency_overrides[dependencies.learner_id] = lambda: "oliver"
    assert client.get(url).status_code == 404
    client.app.dependency_overrides[dependencies.learner_id] = lambda: "emma"
    lesson_db.scope_version += 1
    assert client.get(url).status_code == 409
    assert client.post(url + "/complete").status_code == 409


def test_daily_stop_withholds_results_and_answers(lesson_db, lesson_client):
    client = lesson_client
    first = client.post("assignments/fractions/sessions", json={}).json()
    exercise_id = first["exercise"]["exercise_id"]
    data = {"submission_id": "first", "revision": 0, "response": {"answer": "nimittäjä"}}
    url = f"exercises/{exercise_id}/attempts"
    outcome = client.post(url, json=data).json()
    lesson_db.stopped = True
    limited = client.get("sessions/" + first["session_id"]).json()
    assert limited["status"] == "limit"
    assert not limited["exercise"] and not limited["draft"] and not limited["results"]
    assert client.post(url, json=data).status_code == 403
    assert client.get("attempts/" + outcome["attempt_id"]).status_code == 403


def test_today_actions_are_permitted_and_distinguish_resume(lesson_db, lesson_client):
    url = "assignments/fractions/sessions"
    assert lesson_client.get(url).json()[0]["status"] == "new"
    lesson_client.post(url, json={"objective_id": "skill"})
    assert lesson_client.get(url).json()[0]["status"] == "ongoing"
    lesson_db.stopped = True
    assert lesson_client.get(url).json()[0]["status"] == "limit"
    lesson_db.scope_version += 1
    lesson_db.stopped = False
    assert lesson_client.get(url).json()[0]["status"] == "new"


def test_resume_preserves_identity_without_creating_new_lesson(lesson_db, lesson_client):
    client = lesson_client
    view = client.post("assignments/fractions/sessions", json={}).json()
    path = "sessions/" + view["session_id"]
    assert client.post(path + "/complete").json()["status"] == "summary"
    assert client.post(path + "/resume").json() == view
    lesson_db.stopped = True
    assert client.post(path + "/resume").status_code == 403


def test_clarify_a_handwritten_response_without_losing_it(lesson_db, lesson_client):
    client = lesson_client
    view = client.post("assignments/fractions/sessions", json={}).json()
    url = "exercises/" + view["exercise"]["exercise_id"] + "/attempts"
    uncertain = client.post(
        url,
        json={"submission_id": "drawing", "revision": 0, "response": {"strokes": [[[0.2, 0.3]]]}},
    ).json()
    assert uncertain["correct"] is None
    data = {
        "submission_id": "clarification",
        "revision": 1,
        "response": {"answer": "nimittäjä"},
        "correction_of": uncertain["attempt_id"],
    }
    revised = client.post(url, json=data).json()
    assert revised["correct"]
    assert client.post(url, json=data).json() == revised
    work = client.get("attempts/" + uncertain["attempt_id"] + "/work").json()
    assert work["answer"]["strokes"] == [[[0.2, 0.3]]]
    current = client.get("sessions/" + view["session_id"]).json()
    assert current["completed"] == 1 and len(current["results"]) == 2
