"""Restored account data must never land in a learner-visible workspace."""

from contextlib import closing, nullcontext
import json
from pathlib import Path
import sqlite3
import sys

from cryptography.fernet import Fernet
import pytest

from deeptutor.multi_user import paths
from deeptutor.school_learning.recovery import RecoveryError, backup, capture, restore
from deeptutor.school_learning.recovery import __main__ as command


@pytest.fixture
def snapshot(family, tmp_path):
    source = paths.SYSTEM_ROOT.parent
    student = family.ids["emma"]
    home = source / "users" / student / "user"
    runtime = home / ".runtime"
    runtime.mkdir(parents=True)
    external = tmp_path / "registered"
    external.mkdir()
    with closing(sqlite3.connect(runtime / "workspaces.sqlite3")) as db, db:
        db.execute("CREATE TABLE workspaces(id TEXT PRIMARY KEY,payload TEXT NOT NULL)")
        db.execute("CREATE TABLE metadata(key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        db.execute(
            "INSERT INTO workspaces VALUES('w',?)",
            (json.dumps({"owner_id": student, "workspace_id": "w", "path": str(external)}),),
        )
    key, archive, policy = Fernet.generate_key(), tmp_path / "archive", tmp_path / "policy"
    backup(source, archive, key, [external])
    receipt = capture(source, policy, key)
    return home, external, key, archive, policy, receipt


def test_restore_refuses_original_home_and_registered_roots_before_mkdir(
    snapshot, tmp_path, monkeypatch
):
    home, external, key, archive, policy, proof = snapshot
    # The archive may have been produced on a different runtime installation.
    monkeypatch.setattr(paths, "SYSTEM_ROOT", tmp_path / "other" / "data/system")
    alias = tmp_path / "alias"
    alias.symlink_to(external, target_is_directory=True)
    case_alias = external.with_name(external.name.upper())
    protected = [home, external, alias]
    if case_alias.exists() and case_alias.samefile(external):
        protected.append(case_alias)
    for folder in protected:
        target = folder / "candidate"
        with pytest.raises(RecoveryError, match="isolated"):
            restore(archive, target, key, policy, proof)
        assert not target.exists()
    sibling = tmp_path / "registered-new"
    assert restore(archive, sibling, key, policy, proof).workspaces == 1
    assert (sibling / "data/system/auth/users.json").is_file()


def test_restore_command_refuses_active_runtime_after_move(snapshot, tmp_path, monkeypatch, capsys):
    _, _, key, archive, policy, proof = snapshot
    live = tmp_path / "moved" / "data"
    workspace = live / "user/workspace"
    workspace.mkdir(parents=True)
    keyfile = tmp_path / "key"
    keyfile.write_bytes(key)
    keyfile.chmod(0o600)
    with monkeypatch.context() as mounted:
        mounted.setattr(paths, "SYSTEM_ROOT", live / "system")
        with pytest.raises(RecoveryError, match="isolated"):
            restore(archive, workspace / "candidate", key, policy, proof)
        assert not (workspace / "candidate").exists()
    monkeypatch.setattr(command, "get_runtime_data_root", lambda: live)
    monkeypatch.setattr(command, "environment_lease", lambda **kwargs: nullcontext())

    def run(target: Path):
        monkeypatch.setattr(
            sys,
            "argv",
            [
                "recovery",
                "--key-file",
                str(keyfile),
                "restore",
                str(archive),
                str(target),
                "--policy",
                str(policy),
                "--current-receipt",
                proof,
            ],
        )
        command.main()

    with pytest.raises(SystemExit) as denied:
        run(workspace / "candidate")
    assert denied.value.code == 2 and "isolated" in capsys.readouterr().err
    assert not (workspace / "candidate").exists()
    run(tmp_path / "sibling")
    assert json.loads(capsys.readouterr().out)["workspaces"] == 1
