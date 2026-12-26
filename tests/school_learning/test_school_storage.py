import sqlite3

import pytest

from deeptutor.school_learning.storage import database


def test_atomic_rollback_and_restart(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "school_root", lambda: tmp_path)
    with pytest.raises(RuntimeError):
        with database.transaction() as db:
            assert db.execute("PRAGMA journal_mode").fetchone()[0] == "delete"
            assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 1
            db.execute("INSERT INTO school_parents(parent_id) VALUES('alex')")
            raise RuntimeError("interruption")
    with database.transaction() as db:
        assert db.execute("SELECT count(*) FROM school_parents").fetchone()[0] == 0
        db.execute("INSERT INTO school_parents(parent_id) VALUES('alex')")
    with database.transaction(write=False) as db:
        assert db.execute("SELECT parent_id FROM school_parents").fetchone()[0] == "alex"
        with pytest.raises(sqlite3.OperationalError):
            db.execute("DELETE FROM school_parents")
