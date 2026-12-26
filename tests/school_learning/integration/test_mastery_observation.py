"""Check the signed parent and learner paths for overlapping assignments."""

from tests.school_learning.assignment_fixtures import plan, top
from tests.school_learning.integration.lesson_support import publish_book, publish_lesson


def test_observation_follows_the_selected_assignment_and_current_permissions(family, monkeypatch):
    first, _, book = publish_lesson(family, monkeypatch)
    second, _, _ = publish_book(
        family,
        book,
        {
            **plan(),
            "selection": {"regions": [top(page) for page in book.pages]},
            "deadline": "2027-01-15",
            "target": 5,
        },
    )
    learner_id = family.ids["emma"]
    sheet = f"/students/{learner_id}/evaluation"
    parent = family.as_user("alex")
    offered = parent.get(sheet).json()["assignments"]
    assert {row["deadline"]: "/assignments/" + row["assignment_id"] for row in offered} == {
        "2027-01-08": first,
        "2027-01-15": second,
    }
    assert parent.put(sheet + second, json={"enabled": True}).is_success

    def progress():
        summaries = family.as_user("emma").get("/me/progress").json()["assignments"]
        return {row["deadline"]: row["objectives"][0] for row in summaries}

    goals = progress()
    assert goals["2027-01-15"]["target"] == 5
    assert all(not goal["mastery"]["attempted"] for goal in goals.values())

    def recall(path):
        learner = family.as_user("emma")
        session = learner.post(path + "/sessions", json={}).json()
        url = "/exercises/" + session["exercise"]["exercise_id"]
        assert learner.post(url + "/translation").is_success
        submission = {
            "submission_id": "first-item",
            "revision": 0,
            "response": {"answer": "nimittäjä"},
        }
        attempt = learner.post(url + "/attempts", json=submission).json()
        assert attempt["translated"] and attempt["correct"]
        assert (
            learner.post(url + "/attempts", json=submission).json()["attempt_id"]
            == attempt["attempt_id"]
        )
        assert learner.post("/sessions/" + session["session_id"] + "/complete").is_success
        return attempt["attempt_id"]

    recall(first)
    assert not family.as_user("alex").get(sheet).json()["responses"]
    attempt = recall(second)
    goals = progress()
    assert goals["2027-01-08"]["mastery"]["independent_successes"] == 1
    assert goals["2027-01-15"]["mastery"]["unresolved"] == 1
    rows = family.as_user("alex").get(sheet).json()["responses"]
    assert [row["attempt_id"] for row in rows] == [attempt]
    assert set(rows[0]) == {"attempt_id", "label", "teaching"}
    report = {"attempt_id": attempt, "teaching": "yes"}
    assert family.as_user("alex").put(sheet, json=report).is_success
    assert progress()["2027-01-15"]["mastery"]["assisted"] == 1
    assert (
        family.as_user("admin")
        .put(
            f"/admin/links/{family.ids['alex']}/{learner_id}",
            json={"permissions": ["view_reports", "assign_materials"]},
        )
        .is_success
    )
    parent = family.as_user("alex")
    assert parent.get(sheet).status_code == 403
    assert parent.put(sheet, json={**report, "teaching": "no"}).status_code == 403
    assert progress()["2027-01-15"]["mastery"]["assisted"] == 1
    assert (
        family.as_user("admin")
        .put(
            f"/admin/links/{family.ids['alex']}/{learner_id}",
            json={"permissions": ["view_reports"]},
        )
        .is_success
    )
    assert progress() == {}
