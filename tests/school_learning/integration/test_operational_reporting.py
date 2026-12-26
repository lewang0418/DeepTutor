"""Signed routes and offline service calls emit bounded, anonymous diagnostics."""

import sqlite3

import pytest

from deeptutor.school_learning import operations
from deeptutor.school_learning.application import lessons
from deeptutor.school_learning.recovery import RecoveryError, backup, capture, restore
from tests.school_learning.integration.lesson_support import publish_lesson
from tests.school_learning.test_recovery import offline  # noqa: F401


def test_administrator_observes_failed_and_replayed_saves_without_learning_data(
    family, monkeypatch
):
    path, _, _ = publish_lesson(family, monkeypatch)
    learner = family.as_user("emma")
    session = learner.post(path + "/sessions", json={}).json()
    exercise = session["exercise"]["exercise_id"]
    attempt = "/exercises/" + exercise + "/attempts"
    payload = {"submission_id": "once-only", "revision": 0, "response": {"answer": "nimittäjä"}}
    before = operations.snapshot()
    with monkeypatch.context() as broken:

        def fail(*args):
            raise sqlite3.OperationalError("private school record")

        broken.setattr(lessons, "submit", fail)
        response = learner.post(attempt, json=payload)
        assert response.status_code == 503
        assert "private school record" not in response.text

    first = learner.post(attempt, json=payload)
    assert first.is_success and first.json()["correct"]
    retry = learner.post(attempt, json=payload)
    assert retry.json()["attempt_id"] == first.json()["attempt_id"]
    for actor in ["emma", "alex"]:
        assert family.as_user(actor).get("/admin/diagnostics").status_code == 403
    response = family.as_user("admin").get("/admin/diagnostics")
    assert response.status_code == 200 and "no-store" in response.headers["cache-control"]
    after = response.json()
    for token in [
        *family.ids.values(),
        exercise,
        path,
        session["session_id"],
        "once-only",
        "private school record",
        "nimittäjä",
        "emma",
        "alex",
    ]:
        assert token not in response.text
    for key, n in {"duplicate": 1, "access_denied": 2, "save_failed": 1}.items():
        assert after["counters"][key] - before["counters"][key] == n
    for key, n in {"api": 5, "feedback": 3, "db_wait": 3}.items():
        assert sum(after["latency"]["counts"][key]) - sum(before["latency"]["counts"][key]) >= n
    assert after["disk"]["total_bytes"] >= after["disk"]["free_bytes"]
    assert after["jobs"]["pending_imports"] == 0


def test_feedback_includes_the_learner_gate_and_ignores_invalid_saves(family, monkeypatch):
    from deeptutor.api.routers.school_learning import dependencies
    from deeptutor.school_learning.errors import SchoolError

    path, _, _ = publish_lesson(family, monkeypatch)
    learner = family.as_user("emma")
    session = learner.post(path + "/sessions", json={}).json()
    attempt = "/exercises/" + session["exercise"]["exercise_id"] + "/attempts"
    draft = "/sessions/" + session["session_id"] + "/draft"
    payload = {"submission_id": "once-only", "revision": 0, "response": {"answer": "nimittäjä"}}
    before = operations.snapshot()

    def unavailable(*args, **kwargs):
        raise sqlite3.OperationalError("private storage unavailable")

    with monkeypatch.context() as broken:
        broken.setattr(dependencies, "transaction", unavailable)
        assert learner.post(attempt, json=payload).status_code == 503
        assert (
            learner.put(draft, json={"revision": 0, "response": {"answer": "test"}}).status_code
            == 503
        )

    def no_time(*args, **kwargs):
        raise SchoolError("LEARNING_TIME_EXHAUSTED")

    with monkeypatch.context() as limited:
        limited.setattr(lessons, "submit", no_time)
        assert learner.post(attempt, json=payload).status_code == 403
    assert learner.post(attempt, json={}).status_code == 422
    after = operations.snapshot()
    assert after["counters"]["save_failed"] - before["counters"]["save_failed"] == 2
    assert after["counters"]["access_denied"] == before["counters"]["access_denied"]
    assert (
        sum(after["latency"]["counts"]["feedback"]) - sum(before["latency"]["counts"]["feedback"])
        == 3
    )


def test_offline_counts_both_success_and_failed_verification(offline, tmp_path):  # noqa: F811
    _, root, external, key = offline
    archive = tmp_path / "household"
    before = operations.snapshot()["counters"]
    with pytest.raises(RecoveryError):
        backup(root, archive, key, [])
    backup(root, archive, key, [external])
    state = tmp_path / "policy"
    receipt = capture(root, state, key)
    with pytest.raises(RecoveryError):
        restore(archive, tmp_path / "untrusted", key, state, "invalid")
    restore(archive, tmp_path / "verified", key, state, receipt)
    after = operations.snapshot()["counters"]
    for key in ["backup_ok", "backup_failed", "restore_ok", "restore_failed"]:
        assert after[key] - before[key] == 1
