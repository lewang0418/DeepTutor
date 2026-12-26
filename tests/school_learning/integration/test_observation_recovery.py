"""Rehearse parent observation decisions against an older household backup."""

from cryptography.fernet import Fernet
import pytest

from deeptutor.multi_user import grants, guardians, identity, paths
from deeptutor.school_learning.recovery import RecoveryError, backup, capture, restore
from deeptutor.school_learning.storage import database
from tests.school_learning.integration.lesson_support import publish_lesson


def _snapshot(tmp_path, *, upgrade=False):
    key = Fernet.generate_key()
    backup(
        paths.SYSTEM_ROOT.parent,
        tmp_path / "archive",
        key,
        [],
        kind="upgrade" if upgrade else "daily",
    )
    return key


def _recover(tmp_path, monkeypatch, key, *, upgrade=False):
    proof = capture(paths.SYSTEM_ROOT.parent, tmp_path / "policy", key)
    target = tmp_path / "restored"
    report = restore(tmp_path / "archive", target, key, tmp_path / "policy", proof, upgrade=upgrade)
    # Re-open the recovered copy through the same signed browser routes.
    root = target / "data/system"
    monkeypatch.setattr(paths, "SYSTEM_ROOT", root)
    monkeypatch.setattr(identity, "USERS_FILE", root / "auth/users.json")
    monkeypatch.setattr(guardians, "GUARDIANS_FILE", root / "guardians.json")
    monkeypatch.setattr(grants, "GRANTS_DIR", root / "grants")
    return report


def _prepare(family, monkeypatch):
    lesson, _, _ = publish_lesson(family, monkeypatch)
    sheet = f"/students/{family.ids['emma']}/evaluation"
    assert family.as_user("alex").put(sheet + lesson, json={"enabled": True}).is_success
    assert family.as_user("alex").get(sheet).json()["assignments"][0]["pending"]
    return sheet, lesson


def _answer(family, lesson):
    learner = family.as_user("emma")
    session = learner.post(lesson + "/sessions", json={}).json()
    response = learner.post(
        "/exercises/" + session["exercise"]["exercise_id"] + "/attempts",
        json={"submission_id": "first-item", "revision": 0, "response": {"answer": "nimittäjä"}},
    ).json()
    assert response["correct"]
    return response["attempt_id"]


@pytest.mark.parametrize("event", ["unchanged", "cancelled", "consumed", "replaced", "revoked"])
def test_restore_never_reissues_a_spent_or_withdrawn_request(family, monkeypatch, tmp_path, event):
    sheet, lesson = _prepare(family, monkeypatch)
    key = _snapshot(tmp_path)
    if event in {"cancelled", "replaced"}:
        parent = family.as_user("alex")
        assert parent.put(sheet + lesson, json={"enabled": False}).is_success
        if event == "replaced":
            assert parent.put(sheet + lesson, json={"enabled": True}).is_success
    elif event == "consumed":
        _answer(family, lesson)
        assert not family.as_user("alex").get(sheet).json()["assignments"][0]["pending"]
    elif event == "revoked":
        link = f"/admin/links/{family.ids['alex']}/{family.ids['emma']}"
        assert (
            family.as_user("admin")
            .put(link, json={"permissions": ["view_reports", "assign_materials"]})
            .is_success
        )

    _recover(tmp_path, monkeypatch, key)
    if event == "revoked":
        assert family.as_user("alex").get(sheet).status_code == 403
        with database.transaction(write=False) as db:
            assert not db.execute("SELECT 1 FROM school_observation_requests").fetchone()
        return
    pending = event == "unchanged"
    assert family.as_user("alex").get(sheet).json()["assignments"][0]["pending"] is pending
    attempt = _answer(family, lesson)
    after = family.as_user("alex").get(sheet).json()
    assert not after["assignments"][0]["pending"]
    assert [row["attempt_id"] for row in after["responses"]] == ([attempt] if pending else [])


def test_restore_quarantines_observed_credit_with_a_new_teaching_conflict(
    family, monkeypatch, tmp_path
):
    sheet, lesson = _prepare(family, monkeypatch)
    attempt = _answer(family, lesson)

    def report(teaching):
        return family.as_user("alex").put(sheet, json={"attempt_id": attempt, "teaching": teaching})

    def mastery():
        data = family.as_user("emma").get("/me/progress").json()
        return data["assignments"][0]["objectives"][0]["mastery"]

    assert report("no").is_success
    assert mastery()["independent_successes"] == 1
    key = _snapshot(tmp_path)
    assert report("yes").is_success
    assert mastery()["unresolved"] == 1
    assert family.as_user("alex").get(sheet).json()["responses"][0]["teaching"] == "conflict"
    with pytest.raises(RecoveryError, match="current household backup"):
        _recover(tmp_path, monkeypatch, key)
    assert (tmp_path / "restored/data/system/school-learning/quarantine").is_file()
    assert mastery()["independent_successes"] == 0


@pytest.mark.parametrize("decisions,expected", [(["no"], "no"), (["no", "yes"], "conflict")])
def test_restore_preserves_an_unchanged_teaching_record(
    family, monkeypatch, tmp_path, decisions, expected
):
    sheet, lesson = _prepare(family, monkeypatch)
    attempt = _answer(family, lesson)
    for decision in decisions:
        assert (
            family.as_user("alex")
            .put(sheet, json={"attempt_id": attempt, "teaching": decision})
            .is_success
        )
    key = _snapshot(tmp_path)
    _recover(tmp_path, monkeypatch, key)
    row = family.as_user("alex").get(sheet).json()["responses"][0]
    assert (row["attempt_id"], row["teaching"]) == (attempt, expected)
    data = family.as_user("emma").get("/me/progress").json()
    mastery = data["assignments"][0]["objectives"][0]["mastery"]
    assert mastery["independent_successes"] == int(expected == "no")
    assert mastery["unresolved"] == int(expected == "conflict")


@pytest.mark.parametrize("enabled_again", [False, True])
def test_restore_honors_progress_erasure_before_checking_observations(
    family, monkeypatch, tmp_path, enabled_again
):
    sheet, lesson = _prepare(family, monkeypatch)
    _answer(family, lesson)
    parent = family.as_user("alex")
    assert parent.put(sheet + lesson, json={"enabled": True}).is_success
    key = _snapshot(tmp_path)
    path = f"/students/{family.ids['emma']}/controls"
    before = parent.get(path).json()
    assert parent.put(path, json={**before, "progress": False}).is_success
    if enabled_again:
        assert parent.put(path, json=before).is_success

    _recover(tmp_path, monkeypatch, key)
    with database.transaction(write=False) as db:
        assert not db.execute("SELECT 1 FROM school_observation_requests").fetchone()
        assert not db.execute("SELECT 1 FROM school_evidence").fetchone()
        assert not db.execute("SELECT 1 FROM school_lesson_sessions WHERE observed").fetchone()
    if enabled_again:
        assert not family.as_user("alex").get(sheet).json()["responses"]
    else:
        assert family.as_user("alex").get(sheet).status_code == 403


def test_restore_upgrades_a_household_from_before_observations(household, monkeypatch, tmp_path):
    scripts = database.migrations()
    with monkeypatch.context() as old:
        old.setattr(database, "migrations", lambda: scripts[:5])
        household.grant("alex")
        learner = household.ids["emma"]
        link = f"/admin/links/{household.ids['alex']}/{learner}"
        assert (
            household.as_user("admin")
            .put(
                link,
                json={
                    "permissions": [
                        "view_reports",
                        "manage_student_data",
                        "assign_materials",
                        "manage_learning_time",
                    ]
                },
            )
            .is_success
        )
        lesson, _, _ = publish_lesson(household, monkeypatch)
        key = _snapshot(tmp_path, upgrade=True)
    report = _recover(tmp_path, monkeypatch, key, upgrade=True)
    assert report.version == scripts[-1][0] >= 6
    sheet = household.as_user("alex").get(f"/students/{learner}/evaluation").json()
    assert ["/assignments/" + row["assignment_id"] for row in sheet["assignments"]] == [lesson]
    assert not sheet["assignments"][0]["pending"]
    with database.transaction(write=False) as db:
        assert not db.execute("SELECT 1 FROM school_observation_requests").fetchone()
        assert not db.execute("SELECT 1 FROM school_evidence").fetchone()
