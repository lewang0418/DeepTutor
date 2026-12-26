"""A short series of mistakes must not strand an equivalence learner."""

from datetime import UTC, datetime

from deeptutor.school_learning.application import lessons
from deeptutor.school_learning.storage import database
from tests.school_learning.assignment_fixtures import OTHER, material, plan, top
from tests.school_learning.integration.lesson_support import publish_book


def _assignment(family, monkeypatch):
    monkeypatch.setattr(database, "now", lambda: datetime(2027, 1, 1, 12, tzinfo=UTC))
    book = material(family, monkeypatch, start=42, end=43)
    config = plan() | {
        "selection": {"regions": [top(page) | {"index": 1} for page in book.pages]},
        "goals": [{"goal": OTHER, "concept": "equivalence"}],
    }
    path, _, _ = publish_book(family, book, config)
    return path


def _problem(family, view):
    with database.transaction(write=False) as db:
        return lessons.activity(db, family.ids["emma"], view["exercise"]["exercise_id"]).problem


def _submit(family, view, text, *, original=None):
    task = view["exercise"]["exercise_id"]
    result = family.as_user("emma").post(
        f"/exercises/{task}/attempts",
        json={
            "submission_id": "revised" if original else "first",
            "revision": view["draft"]["revision"],
            "correction_of": original,
            "response": {
                "answer": text,
                "reasoning": "Sama määrä jaetaan pienempiin osiin." if original else "",
            },
        },
    )
    assert result.is_success, result.text
    return result.json()


def _next(family, view):
    return family.as_user("emma").post(
        "/sessions/" + view["session_id"] + "/advance",
        json={"exercise_id": view["exercise"]["exercise_id"]},
    )


def _miss(family, view):
    problem = _problem(family, view)
    text = (
        "osoittaja"
        if problem.template == "term"
        else "9"
        if not problem.options
        else problem.labels[0]
    )
    receipt = _submit(family, view, text)
    assert receipt["correct"] is False
    return receipt


def test_fresh_simple_comparison_after_three_distinct_strip_errors_and_correction(
    family, monkeypatch
):
    path = _assignment(family, monkeypatch)
    learner = family.as_user("emma")
    item = learner.post(path + "/sessions", json={}).json()
    seen = set()
    for index in range(5):
        problem = _problem(family, item)
        assert problem.problem_id not in seen
        seen.add(problem.problem_id)
        if index >= 2:
            assert item["exercise"]["simpler"] and problem.template == "strips"
        receipt = _miss(family, item)
        if index < 4:
            item = _next(family, item).json()
    item = learner.get("/sessions/" + item["session_id"]).json()
    fixed = _submit(family, item, "Yhtä suuret", original=receipt["attempt_id"])
    assert fixed["correct"] and fixed["next_step"] == "simpler"
    response = _next(family, item)
    assert response.is_success, response.text
    item = response.json()
    problem = _problem(family, item)
    assert item["exercise"]["simpler"] and max(problem.left, problem.right) <= 6
    assert problem.problem_id not in seen and not item["help_turn"]
    assert _submit(family, item, problem.key)["next_step"] == "return"
    assert not _next(family, item).json()["exercise"]["simpler"]


def test_exhausted_simple_comparisons_offer_scoped_practice_without_a_repeat(family, monkeypatch):
    path = _assignment(family, monkeypatch)
    learner = family.as_user("emma")
    item = learner.post(path + "/sessions", json={}).json()
    seen = set()
    for _ in range(20):
        problem = _problem(family, item)
        assert problem.problem_id not in seen
        seen.add(problem.problem_id)
        _miss(family, item)
        response = _next(family, item)
        if not response.is_success:
            break
        item = response.json()
    assert response.status_code == 409
    assert response.json()["detail"]["error_code"] == "PRACTICE_VARIANT_UNAVAILABLE"
    session = "/sessions/" + item["session_id"]
    item = learner.get(session).json()
    draft = item["draft"] | {"response": {"answer": problem.key, "reasoning": "Sama"}}
    saved = learner.put(session + "/draft", json=draft)
    assert saved.is_success
    resumed = learner.post(path + "/sessions", json={"kind": "practice"}).json()
    assert resumed["draft"] == saved.json()
    corrected = _submit(family, resumed, problem.key, original=item["last_result"]["attempt_id"])
    assert corrected["correct"] and corrected["next_step"] == "simpler"
    original = learner.post(session + "/complete").json()
    assert original["status"] == "summary" and original["completed"] == len(seen)
    practice = learner.post(path + "/sessions", json={"kind": "practice"}).json()
    assert practice["session_id"] == original["session_id"]
    assert practice["objective_id"] == item["objective_id"] and practice["exercise"]["simpler"]
    assert practice["completed"] == len(seen) and len(practice["results"]) == len(seen) + 1
    problem = _problem(family, practice)
    assert problem.problem_id not in seen and max(problem.left, problem.right) <= 6
    assert learner.post(path + "/sessions", json={"kind": "practice"}).json() == practice
    assert _submit(family, practice, problem.key)["next_step"] == "return"
    assert not _next(family, practice).json()["exercise"]["simpler"]
