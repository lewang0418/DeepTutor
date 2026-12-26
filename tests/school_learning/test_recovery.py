"""Offline upgrade rehearsals use disposable runtime roots only."""

import json
from pathlib import Path
import sqlite3

from cryptography.fernet import Fernet
import pytest

from deeptutor.multi_user import paths
from deeptutor.school_learning.recovery import RecoveryError, backup, capture, restore
from deeptutor.school_learning.security import record_event
from deeptutor.school_learning.storage import database


@pytest.fixture
def offline(family, tmp_path):
    h = family
    root = paths.SYSTEM_ROOT.parent
    external = tmp_path / "registered"
    private = external / ".deeptutor/data/learning"
    private.mkdir(parents=True)
    (private / "mastery.json").write_text('{"assessed":3,"self_reported":5}')
    (external / "notes.md").write_text("only household may read")
    for folder in ("sessions", "practice", "knowledge", "textbooks"):
        dest = root / "user" / folder
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "records.json").write_text(json.dumps({"owner": h.ids["emma"], "id": "same-id"}))
    runtime = root / "user/.runtime"
    runtime.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(runtime / "workspaces.sqlite3") as db:
        db.execute("CREATE TABLE workspaces(id TEXT PRIMARY KEY, payload TEXT NOT NULL)")
        db.execute("CREATE TABLE metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL)")
        for i, folder in enumerate((external, root / "user/textbooks")):
            key = f"w{i}"
            db.execute(
                "INSERT INTO workspaces VALUES(?,?)",
                (
                    key,
                    json.dumps(
                        {"owner_id": h.ids["alex"], "workspace_id": key, "path": str(folder)}
                    ),
                ),
            )
    for child in ("emma", "lee"):
        who = h.ids[child]
        with database.transaction() as db:
            record_event(db, who, "a", "progress", child + "-confidential")
        folder = database.asset_dir(who)
        folder.mkdir(parents=True)
        (folder / "page").write_text("secret page")
    return h, root, external, Fernet.generate_key()


def test_encrypted_restore_ownership_and_migration_twice(offline, tmp_path, monkeypatch):
    from deeptutor.school_learning.security import providers

    h, root, external, key = offline
    archive = tmp_path / "snapshot"
    state = tmp_path / "private"
    with pytest.raises(RecoveryError):
        backup(root, archive, key, [])
    result = backup(root, archive, key, [external], kind="upgrade")
    assert result.files >= 10 and result.workspaces == 2
    raw = archive.read_bytes()
    for secret in (
        b"secret page",
        b"emma-confidential",
        b"notes.md",
        b"auth/users",
        b"only household may read",
    ):
        assert secret not in raw
    assert not archive.stat().st_mode & 0o077
    receipt = capture(root, state, key)
    current = database.migrations()
    new_version = current[-1][0] + 1
    monkeypatch.setattr(
        database,
        "migrations",
        lambda: (
            *current,
            (
                new_version,
                "CREATE TABLE trial(id TEXT PRIMARY KEY); INSERT INTO trial VALUES('ok');",
            ),
        ),
    )
    monkeypatch.setattr(
        providers, "configured", lambda purpose: pytest.fail("provider during recovery")
    )
    target = tmp_path / "candidate"
    report = restore(archive, target, key, state, receipt, upgrade=True)
    assert report.files == result.files and report.students == 2 and report.links == 2
    assert report.version == new_version
    assert not (target / "data/system/school-learning/quarantine").exists()
    for _ in range(2):
        with sqlite3.connect(target / "data/user/.runtime/workspaces.sqlite3") as db:
            rows = [
                json.loads(r[0]) for r in db.execute("SELECT payload FROM workspaces ORDER BY id")
            ]
            assert rows[0]["owner_id"] == h.ids["alex"] and rows[0]["workspace_id"] == "w0"
            assert Path(rows[0]["path"]).is_relative_to(target)
            assert (
                Path(rows[0]["path"], ".deeptutor/data/learning/mastery.json").read_text()
                == '{"assessed":3,"self_reported":5}'
            )
            assert Path(rows[1]["path"]) == target / "data/user/textbooks"
        with sqlite3.connect(target / "data/system/school-learning/school_learning.sqlite3") as db:
            assert db.execute("PRAGMA user_version").fetchone()[0] == new_version
            assert db.execute("SELECT id FROM trial").fetchone()[0] == "ok"
            assert db.execute("SELECT count(*) FROM school_events").fetchone()[0] == 2
    monkeypatch.setattr(database, "migrations", lambda: current)
    prior = tmp_path / "rollback"
    assert restore(archive, prior, key, state, receipt).version == current[-1][0]
    for folder in ("sessions", "practice", "knowledge", "textbooks"):
        file = Path("user") / folder / "records.json"
        assert (
            (root / file).read_bytes()
            == (prior / "data" / file).read_bytes()
            == (target / "data" / file).read_bytes()
        )
    assert (root / "system/auth/users.json").read_bytes() == (
        prior / "data/system/auth/users.json"
    ).read_bytes()


def test_old_backup_cannot_restore_revoked_or_deleted_data(offline, tmp_path):
    h, root, external, key = offline
    archive = tmp_path / "snapshot"
    state = tmp_path / "private"
    backup(root, archive, key, [external])
    old = capture(root, tmp_path / "old", key)
    e = h.ids["emma"]
    other = h.ids["lee"]
    assert (
        h.as_user("alex")
        .request("DELETE", f"/students/{e}/data", json={"previous": None})
        .is_success
    )
    assert (
        h.as_user("admin")
        .put(f"/admin/links/{h.ids['alex']}/{other}", json={"permissions": []})
        .is_success
    )
    receipt = capture(root, state, key)
    assert receipt != old
    for i, (current, proof) in enumerate(
        ((tmp_path / "old", receipt), (state, None), (tmp_path / "absent", receipt))
    ):
        target = tmp_path / f"blocked-{i}"
        with pytest.raises(RecoveryError):
            restore(archive, target, key, current, proof)
        assert (target / "data/system/school-learning/quarantine").is_file()
    target = tmp_path / "clean"
    report = restore(archive, target, key, state, receipt)
    assert report.students == 2 and report.links == 1
    for _ in range(2):
        directory = target / "data/system/school-learning"
        assert not (directory / "assets" / e).exists()
        assert (directory / "assets" / other / "page").read_text() == "secret page"
        with sqlite3.connect(directory / "school_learning.sqlite3") as db:
            assert not db.execute(
                "SELECT value FROM school_events WHERE student_id=?", (e,)
            ).fetchall()
            assert (
                db.execute(
                    "SELECT count(*) FROM school_links WHERE student_id=?", (other,)
                ).fetchone()[0]
                == 0
            )
            assert (
                db.execute(
                    "SELECT value FROM school_events WHERE student_id=?", (other,)
                ).fetchone()[0]
                == "lee-confidential"
            )
            assert not db.execute("SELECT * FROM school_consents").fetchall()
        links = json.loads((directory.parent / "guardians.json").read_text())
        assert not [r for r in links if r["learner_user_id"] == other and not r["revoked_at"]]


def test_restore_refuses_tamper_stale_inventory_expiry_and_existing_directory(
    offline, tmp_path, monkeypatch
):
    from datetime import timedelta

    h, root, external, key = offline
    archive = tmp_path / "snapshot"
    backup(root, archive, key, [external], days=3)
    state = tmp_path / "private"
    receipt = capture(root, state, key)
    bad = tmp_path / "tamper"
    data = bytearray(archive.read_bytes())
    data[60] ^= 1
    bad.write_bytes(data)
    for i, (source, credential) in enumerate(((bad, key), (archive, Fernet.generate_key()))):
        target = tmp_path / f"damaged{i}"
        with pytest.raises(RecoveryError):
            restore(source, target, credential, state, receipt)
        assert (target / "data/system/school-learning/quarantine").exists()
    with pytest.raises(RecoveryError):
        restore(archive, root, key, state, receipt)
    assert not (root / "data").exists()
    future = database.now() + timedelta(days=4)
    monkeypatch.setattr(database, "now", lambda: future)
    with pytest.raises(RecoveryError):
        restore(archive, tmp_path / "expired", key, state, receipt)


def test_later_retention_limits_apply_to_old_records(offline, tmp_path, monkeypatch):
    from datetime import timedelta

    h, root, external, key = offline
    archive = tmp_path / "snapshot"
    backup(root, archive, key, [external])
    state = tmp_path / "private"
    assert (
        h.as_user("alex")
        .put(
            f"/students/{h.ids['emma']}/controls",
            json={"progress": True, "reasoning": False, "retention_days": 1, "suggestions": False},
        )
        .is_success
    )
    future = database.now() + timedelta(days=2)
    monkeypatch.setattr(database, "now", lambda: future)
    receipt = capture(root, state, key)
    target = tmp_path / "after"
    restore(archive, target, key, state, receipt)
    with sqlite3.connect(target / "data/system/school-learning/school_learning.sqlite3") as db:
        assert db.execute("SELECT value FROM school_events").fetchall() == [("lee-confidential",)]


def test_disallowed_paths_and_broken_upgrade_stay_offline(offline, tmp_path, monkeypatch):
    _, root, external, key = offline
    archive = tmp_path / "snapshot"
    backup(root, archive, key, [external])
    state = tmp_path / "private"
    receipt = capture(root, state, key)
    current = database.migrations()
    monkeypatch.setattr(
        database, "migrations", lambda: (*current, (99, "DELETE FROM school_students;"))
    )
    target = tmp_path / "failed"
    with pytest.raises(RecoveryError):
        restore(archive, target, key, state, receipt, upgrade=True)
    assert (target / "data/system/school-learning/quarantine").is_file()
    (external / "unexpected").symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(RecoveryError):
        backup(root, tmp_path / "invalid", key, [external])


def test_upgrade_untouched_baseline_without_a_school_store(tmp_path):
    key = Fernet.generate_key()
    data = tmp_path / "before" / "data"
    (data / "user").mkdir(parents=True)
    file = data / "user/history.json"
    file.write_text('{"synthetic":"history"}')
    vault = tmp_path / "vault"
    backup(data, vault, key, [], kind="upgrade")
    state = tmp_path / "receipt"
    proof = capture(data, state, key)
    new = tmp_path / "after"
    result = restore(vault, new, key, state, proof, upgrade=True)
    assert result.students == 0
    assert (new / "data/user/history.json").read_bytes() == file.read_bytes()
    assert not (data / "system").exists()


def test_restore_never_reactivates_a_withdrawn_approval_or_partial_setup(
    offline, tmp_path, monkeypatch
):
    from deeptutor.school_learning.security import providers
    from deeptutor.services.llm.config import LLMConfig

    h, root, external, key = offline
    config = LLMConfig(model="demo", api_key="test-key", base_url="https://synthetic.invalid/api")
    monkeypatch.setattr(providers, "configured", lambda purpose: config)
    path = f"/students/{h.ids['emma']}/processing"
    choice = {"purpose": "generation", "enabled": True, "provider": "synthetic.invalid"}
    assert h.as_user("alex").put(path, json=choice).is_success
    backup(root, tmp_path / "backup", key, [external])
    assert h.as_user("alex").put(path, json={**choice, "enabled": False}).is_success
    state = tmp_path / "receipt"
    proof = capture(root, state, key)
    new = tmp_path / "clean"
    restore(tmp_path / "backup", new, key, state, proof)
    with sqlite3.connect(new / "data/system/school-learning/school_learning.sqlite3") as db:
        assert not db.execute("SELECT * FROM school_consents").fetchall()
