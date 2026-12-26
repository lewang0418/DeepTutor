"""Stories 6.1 and 6.7. Read models check the authenticated principal on every request."""

import sqlite3

import pytest

from deeptutor.multi_user import guardians
from deeptutor.school_learning.application import mastery
from deeptutor.school_learning.storage import database, evidence


def test_private_evaluation_rechecks_permissions_on_read_write_and_replay(study_group, event):
    h = study_group.h
    child = h.ids["emma"]
    path = f"/students/{child}/evaluation"
    report = {"attempt_id": "answer-1", "teaching": "no"}
    for person in ("admin", "kim", "emma", "lee"):
        assert h.as_user(person).get(path).status_code == 403
        assert h.as_user(person).put(path, json=report).status_code == 403

    client = h.as_user("alex")
    response = client.put(path + "/assignments/assignment", json={"enabled": True})
    assert response.status_code == 200 and response.json()["assignments"][0]["pending"]
    assert client.put(path + "/assignments/other", json={"enabled": True}).status_code == 409
    with database.transaction() as db:
        assert mastery.claim_observed(db, child, "assignment")
        evidence.append(db, event(1, student_id=child, observed=True, translated=True))
    sheet = client.get(path)
    assert sheet.status_code == 200
    assert sheet.headers["Cache-Control"] == "private, no-store"
    assert set(sheet.json()["responses"][0]) == {"attempt_id", "label", "teaching"}
    assert sheet.json()["responses"][0]["attempt_id"] == report["attempt_id"]
    assert client.put(f"/students/{h.ids['lee']}/evaluation", json=report).status_code == 404
    denied = client.put(path, json={**report, "notes": "sensitive commentary"})
    assert denied.status_code == 422 and "sensitive commentary" not in denied.text
    assert client.put(path, json=report).json() == client.put(path, json=report).json()
    assert client.get("/me/progress").status_code == 403
    result = h.as_user("emma").get("/me/progress")
    assert result.status_code == 200 and "answer-1" not in result.text
    assert result.json()["assignments"][0]["objectives"][0]["mastery"]["independent_successes"] == 1
    assert h.as_user("lee").get("/me/progress").json()["assignments"][0]["assessed"] == 0
    study_group.grant("emma", ["view_reports"])
    assert h.as_user("alex").get(path).status_code == 403
    study_group.grant("emma", ["view_reports", "manage_student_data"])
    assert h.as_user("alex").get(path).is_success
    guardians.revoke_relationships_for_user(child, reason="synthetic household test")
    assert client.get(path).status_code == 403
    assert client.put(path, json=report).status_code == 403
    assert client.get(f"/students/{h.ids['lee']}/evaluation").is_success


def test_no_client_grade_edits_or_cached_replay(study_group):
    h = study_group.h
    for path in ("/me/progress", "/me/reviews"):
        assert h.as_user("alex").get(path).status_code == 403
        assert h.as_user("admin").get(path).status_code == 403
        assert h.as_user("emma").get(path).status_code == 200
        assert h.as_user("emma").put(path, json={"level": 5}).status_code == 405
        assert (
            h.as_user("emma").get(path, headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403
        )
    h.client.headers.pop("Authorization")
    assert h.client.get("/me/reviews").status_code in (401, 403)


def test_failed_migration_rolls_back_tables_and_version(tmp_path, monkeypatch):
    versions = dict(database.migrations())
    with sqlite3.connect(tmp_path / "migration.db", isolation_level=None) as db:
        db.execute("PRAGMA foreign_keys=ON")
        base = (
            (1, versions[1]),
            (
                3,
                """
            CREATE TABLE school_assignments(assignment_id TEXT PRIMARY KEY);
            CREATE TABLE school_assignment_objectives(objective_id TEXT PRIMARY KEY);
        """,
            ),
        )
        monkeypatch.setattr(database, "migrations", lambda: base)
        database.migrate(db)
        db.execute("INSERT INTO school_students(student_id) VALUES ('child')")
        script = versions[6]
        monkeypatch.setattr(
            database, "migrations", lambda: (*base, (6, script + "\nINVALID STATEMENT;"))
        )
        with pytest.raises(sqlite3.OperationalError):
            database.migrate(db, verified_upgrade=True)
        assert db.execute("PRAGMA user_version").fetchone()[0] == 3
        assert not db.execute(
            "SELECT name FROM sqlite_master WHERE name='school_evidence'"
        ).fetchall()
        monkeypatch.setattr(database, "migrations", lambda: (*base, (6, script)))
        database.migrate(db, verified_upgrade=True)
        assert db.execute("PRAGMA user_version").fetchone()[0] == 6
        assert db.execute("SELECT student_id FROM school_students").fetchone()[0] == "child"
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
