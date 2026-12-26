"""A scheduled session must still be backed by the learner's current evidence."""

from datetime import UTC, datetime, timedelta

import pytest

from deeptutor.school_learning.storage import database
from tests.school_learning.integration.lesson_support import publish_lesson
from tests.school_learning.integration.review_support import answer, level_four, submission


def unavailable(response):
    assert response.status_code == 409, response.text
    assert response.json()["detail"]["error_code"] == "REVIEW_UNAVAILABLE"


@pytest.mark.parametrize("kind", ["teach_back", "delayed"])
def test_conflicting_teaching_revokes_open_check_but_preserves_receipts(family, monkeypatch, kind):
    clock = [datetime(2027, 1, 1, 12, tzinfo=UTC)]
    path, first_id = level_four(family, monkeypatch, clock, observed=True)
    clock[0] += timedelta(days=7)
    learner = family.as_user("emma")
    item = learner.post(path + "/sessions", json={"kind": kind}).json()
    session = "/sessions/" + item["session_id"]
    if kind == "delayed":
        first = "/exercises/" + item["exercise"]["exercise_id"] + "/attempts"
        first_body = submission(family, item)
        receipt = learner.post(first, json=first_body).json()
        item = learner.post(
            session + "/advance",
            json={
                "exercise_id": item["exercise"]["exercise_id"],
            },
        ).json()
        assert item["completed"] == 1
    exercise = "/exercises/" + item["exercise"]["exercise_id"]
    next_body = submission(family, item)

    # A previous 'no' is now contradicted. Without this first recall there is no Level 4.
    sheet = f"/students/{family.ids['emma']}/evaluation"
    report = family.as_user("alex").put(sheet, json={"attempt_id": first_id, "teaching": "yes"})
    assert report.is_success, report.text
    learner = family.as_user("emma")
    grade = learner.get("/me/progress").json()["assignments"][0]["objectives"][0]["mastery"]
    assert grade["level"] == 0 and kind not in grade["due"]
    unavailable(learner.get(session))
    unavailable(learner.post(session + "/resume"))
    unavailable(learner.post(path + "/sessions", json={"kind": kind}))
    unavailable(learner.post(exercise + "/translation"))
    unavailable(learner.put(session + "/draft", json=item["draft"]))
    unavailable(learner.post(exercise + "/attempts", json=next_body))
    unavailable(
        learner.post(session + "/advance", json={"exercise_id": item["exercise"]["exercise_id"]})
    )
    if kind == "delayed":
        assert learner.post(first, json=first_body).json()["attempt_id"] == receipt["attempt_id"]
        assert learner.get("/attempts/" + receipt["attempt_id"]).is_success
    assert learner.get("/me/progress").json()["assignments"][0]["objectives"][0]["mastery"] == grade
    ended = learner.post(session + "/complete")
    assert ended.is_success and ended.json()["exercise"] is None
    unavailable(learner.post(session + "/resume"))


def test_replacement_early_review_gets_new_work_after_expired_prerequisite(family, monkeypatch):
    clock = [datetime(2027, 1, 1, 12, tzinfo=UTC)]
    monkeypatch.setattr(database, "now", lambda: clock[0])
    path, _, _ = publish_lesson(family, monkeypatch)
    learner = family.as_user("emma")

    def practise():
        item = learner.post(path + "/sessions", json={"kind": "practice"}).json()
        assert answer(family, item)["correct"]
        assert learner.post("/sessions/" + item["session_id"] + "/complete").is_success

    practise()
    clock[0] += timedelta(days=2)
    first = learner.post(path + "/sessions", json={"kind": "early"}).json()
    old = "/sessions/" + first["session_id"]
    assert learner.post(old + "/resume").json()["exercise"] == first["exercise"]
    controls = f"/students/{family.ids['emma']}/controls"
    parent = family.as_user("alex")
    settings = parent.get(controls).json()
    assert parent.put(controls, json={**settings, "retention_days": 1}).is_success
    assert parent.put(controls, json=settings).is_success
    learner = family.as_user("emma")
    assert not learner.get("/me/reviews").json()["reviews"]
    unavailable(learner.get(old))
    unavailable(learner.post(path + "/sessions", json={"kind": "early"}))
    assert learner.post(old + "/complete").is_success

    practise()
    clock[0] += timedelta(days=2)
    unavailable(learner.post(old + "/resume"))
    replacement = learner.post(path + "/sessions", json={"kind": "early"}).json()
    assert replacement["session_id"] != first["session_id"]
    assert replacement["exercise"]["exercise_id"] != first["exercise"]["exercise_id"]
    # Repeating Finish on a retired incomplete set must not reopen it or invalidate its replacement.
    assert learner.post(old + "/complete").is_success
    current = "/sessions/" + replacement["session_id"]
    assert answer(family, replacement)["correct"]
    assert not learner.get("/me/reviews").json()["reviews"]
    assert learner.get(current).json()["last_result"]["correct"]
    assert learner.post(current + "/complete").json()["status"] == "completed"
