"""Check the seven-day observation window through real signed school endpoints."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from deeptutor.school_learning.application import lessons
from deeptutor.school_learning.storage import database
from tests.school_learning.integration.lesson_support import publish_lesson
from tests.school_learning.integration.review_support import answer


def test_only_independent_explanations_for_this_child_and_goal_trigger_help(family, monkeypatch):
    begin = datetime(2027, 1, 1, 12, tzinfo=UTC)
    now = begin
    monkeypatch.setattr(database, "now", lambda: now)
    path, _, _ = publish_lesson(family, monkeypatch)
    student = family.ids["emma"]
    view = family.as_user("emma").post(path + "/sessions", json={}).json()
    session = "/sessions/" + view["session_id"]

    def advance():
        response = family.as_user("emma").post(
            session + "/advance", json={"exercise_id": view["exercise"]["exercise_id"]}
        )
        assert response.is_success, response.text
        return response.json()

    def observation(child="emma"):
        response = family.as_user("alex").get("/students/" + family.ids[child] + "/insights")
        assert response.is_success and response.json()["student_id"] == family.ids[child]
        assert "on suurempi kuin" not in response.text
        return response.json()["observations"]

    for _ in range(2):
        assert answer(family, view)["correct"]
        view = advance()
    for elapsed in (0, 2, 5):
        now = begin + timedelta(days=elapsed)
        if elapsed == 5:
            # Two independent errors offer a simpler question. Only a
            # fresh comparison at the original difficulty can complete FR44.
            with database.transaction(write=False) as db:
                simpler = lessons.activity(
                    db, student, view["exercise"]["exercise_id"], active=False
                ).problem
            assert simpler.difficulty == "simpler"
            assert answer(family, view)["correct"]
            assert observation() == []
            view = advance()
        exercise = view["exercise"]["exercise_id"]
        with database.transaction(write=False) as db:
            problem = lessons.activity(db, student, exercise, active=False).problem
        assert problem.difficulty == "standard"
        smaller, larger = sorted((problem.left, problem.right))
        learner = family.as_user("emma")
        if elapsed == 2:
            assert learner.post("/exercises/" + exercise + "/translation").is_success
        submission = {
            "submission_id": uuid4().hex,
            "revision": view["draft"]["revision"],
            "response": {
                "answer": f"1/{larger}",
                "reasoning": f"{larger} on suurempi kuin {smaller}.",
            },
        }
        attempts = "/exercises/" + exercise + "/attempts"
        first = learner.post(attempts, json=submission).json()
        assert first["correct"] is False and first["reasoning"] is False
        assert learner.post(attempts, json=submission).json()["attempt_id"] == first["attempt_id"]
        if elapsed != 5:
            assert observation() == []
            view = advance()

    (finding,) = observation()
    assert finding["kind"] == "larger_denominator"
    assert len(finding["occurrences"]) == 3 and not finding["corrected_at"]
    assert observation("lee") == []
    revision = {
        "submission_id": uuid4().hex,
        "revision": first["revision"],
        "correction_of": first["attempt_id"],
        "response": {
            "answer": problem.key,
            "reasoning": "Kun sama kokonainen jaetaan useampaan yhtä suureen osaan, palat pienenevät.",
        },
    }
    assert family.as_user("emma").post(attempts, json=revision).json()["correct"]
    (fixed,) = observation()
    assert fixed["corrected_at"] and fixed["occurrences"] == finding["occurrences"]
    now = begin + timedelta(hours=168)
    assert observation() == []
    now -= timedelta(minutes=1)
    assert len(observation()) == 1
    controls = "/students/" + student + "/controls"
    original = family.as_user("alex").get(controls).json()
    for enabled in (False, True):
        assert (
            family.as_user("alex").put(controls, json={**original, "reasoning": enabled}).is_success
        )
        assert observation() == []
        parent = family.as_user("alex").get(f"/students/{student}/insights").json()["progress"]
        learner = family.as_user("emma").get("/me/progress").json()
        for report in (parent, learner):
            grade = report["assignments"][0]["objectives"][0]["mastery"]
            assert grade["latest"]["reasoning"] is True
            assert all(row["reasoning"] is not False for row in grade["results"])
        with database.transaction(write=False) as db:
            assert not db.execute(
                """SELECT 1 FROM school_evidence WHERE student_id=?
                   AND (misconception IS NOT NULL OR reasoning=0)""",
                (student,),
            ).fetchone()
