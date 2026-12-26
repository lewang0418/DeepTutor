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


def test_ambiguous_fifth_item_needs_a_new_set_before_any_recall_award(family, monkeypatch):
    from tests.school_learning.integration.review_support import submission

    clock = [datetime(2027, 1, 1, 12, tzinfo=UTC)]
    path, _ = level_four(family, monkeypatch, clock)
    clock[0] += timedelta(days=7)
    learner = family.as_user("emma")

    def grade():
        return learner.get("/me/progress").json()["assignments"][0]["objectives"][0]["mastery"]

    before = learner.get("/me/achievements").json()
    started = []
    for trial in range(2):
        view = learner.post(path + "/sessions", json={"kind": "delayed"}).json()
        session = "/sessions/" + view["session_id"]
        assert session not in started
        started.append(session)
        for index in range(5):
            exercise = view["exercise"]["exercise_id"]
            if index < 4:
                assert answer(family, view)["events"] == []
                view = learner.post(session + "/advance", json={"exercise_id": exercise}).json()
                continue
            url = "/exercises/" + exercise + "/attempts"
            attempt = submission(family, view)
            if trial == 0:
                attempt["response"]["answer"] = "En osaa sanoa"
                unclear = learner.post(url, json=attempt).json()
                assert unclear["correct"] is None and not unclear["events"]
                assert grade()["delayed"]["count"] == 4 and grade()["day_seven_hits"] is None
                retry = submission(
                    family,
                    view,
                    reasoning="Kun sama kokonainen jaetaan useampaan yhtä suureen osaan, palat pienenevät.",
                )
                retry.update(revision=unclear["revision"], correction_of=unclear["attempt_id"])
                fixed = learner.post(url, json=retry).json()
                assert fixed["correct"] and not fixed["events"]
                assert "delayed" in grade()["due"]
            else:
                result = learner.post(url, json=attempt).json()
                assert result["correct"] and result["events"] == ["recall:7"]
                assert not learner.post(url, json=attempt).json()["events"]
        assert learner.post(session + "/complete").json()["status"] == "completed"
    assert grade()["day_seven_hits"] == 5 and grade()["due"] == ["teach_back"]
    assert learner.get("/me/achievements").json() == before
