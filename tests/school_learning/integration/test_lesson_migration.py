"""Upgrade an isolated copy, verify cascade boundaries and inject rollback failure."""

from contextlib import closing
import sqlite3

import pytest

from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage import database


def test_lesson_upgrade_and_atomic_rollback(monkeypatch, tmp_path):
    previous = (
        3,
        """CREATE TABLE school_students(student_id TEXT PRIMARY KEY);
CREATE TABLE school_assignments(assignment_id TEXT PRIMARY KEY);
CREATE TABLE school_assignment_objectives(objective_id TEXT PRIMARY KEY);
""",
    )
    script = dict(database.migrations())[4]
    with (
        closing(sqlite3.connect(tmp_path / "previous.sqlite")) as db,
        closing(sqlite3.connect(tmp_path / "copy.sqlite")) as copy,
    ):
        db.execute("PRAGMA foreign_keys=ON")
        copy.execute("PRAGMA foreign_keys=ON")
        monkeypatch.setattr(database, "migrations", lambda: (previous,))
        database.migrate(db)
        with db:
            db.execute("INSERT INTO school_students VALUES('student')")
            db.execute("INSERT INTO school_assignments VALUES('assignment')")
            db.execute("INSERT INTO school_assignment_objectives VALUES('objective')")
        db.backup(copy)
        monkeypatch.setattr(database, "migrations", lambda: (previous, (4, script)))
        with pytest.raises(SchoolError, match="SCHOOL_UPGRADE_REQUIRED"):
            database.migrate(copy)
        monkeypatch.setattr(
            database, "migrations", lambda: (previous, (4, script + "\nINVALID SQL;\n"))
        )
        with pytest.raises(sqlite3.OperationalError):
            database.migrate(copy, verified_upgrade=True)
        assert tuple(db.iterdump()) == tuple(copy.iterdump())
        assert copy.execute("PRAGMA user_version").fetchone() == (3,)
        monkeypatch.setattr(database, "migrations", lambda: (previous, (4, script)))
        database.migrate(copy, verified_upgrade=True)
        database.migrate(copy)
        assert copy.execute("PRAGMA user_version").fetchone() == (4,)
        assert copy.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert not copy.execute("PRAGMA foreign_key_check").fetchall()
        assert copy.execute("SELECT student_id FROM school_students").fetchall() == [("student",)]
        assert db.execute("PRAGMA user_version").fetchone() == (3,)
