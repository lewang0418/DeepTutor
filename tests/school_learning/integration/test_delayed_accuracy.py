"""A delayed set assesses accuracy. Independent reasoning is checked in the teach-back."""

from datetime import UTC, datetime, timedelta

from deeptutor.school_learning.lessons.coaching import UNCERTAIN
from tests.school_learning.integration.review_support import answer, level_four


def test_seven_day_accuracy_and_teach_back_remain_distinct(family, monkeypatch):
    clock = [datetime(2027, 1, 1, 12, tzinfo=UTC)]
    path, _ = level_four(family, monkeypatch, clock)
    clock[0] += timedelta(days=7)
    learner = family.as_user("emma")

    def progress():
        return learner.get("/me/progress").json()["assignments"][0]["objectives"][0]["mastery"]

    work = learner.post(path + "/sessions", json={"kind": "delayed"}).json()
    session = "/sessions/" + work["session_id"]
    assert work["total"] == 5
    for index in range(5):
        task = work["exercise"]
        assert not task["reason_required"] and "Perustele" not in task["question"]
        result = answer(family, work, reasoning="Kalat lentävät." if index == 0 else "")
        assert result["correct"] and result["reasoning"] is None
        assert result["feedback"] != UNCERTAIN
        if index < 4:
            work = learner.post(
                session + "/advance", json={"exercise_id": task["exercise_id"]}
            ).json()
    assert learner.post(session + "/complete").json()["status"] == "completed"
    status = progress()
    assert status["level"] == 4 and status["day_seven_hits"] == 5
    assert status["due"] == ["teach_back"]
    teaching = learner.post(path + "/sessions", json={"kind": "teach_back"}).json()
    assert teaching["exercise"]["reason_required"]
    unclear = answer(family, teaching, reasoning="Kalat lentävät.")
    assert unclear["feedback"] == UNCERTAIN and unclear["reasoning"] is None
    status = progress()
    assert status["level"] == 4 and not status["teach_back"]
