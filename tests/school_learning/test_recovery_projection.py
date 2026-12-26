"""Preserve original lesson data and independently verify the v5 lesson backfill."""

from contextlib import closing
import sqlite3

from cryptography.fernet import Fernet
import pytest

from deeptutor.multi_user import paths
from deeptutor.school_learning.recovery import RecoveryError, backup, capture, restore
from deeptutor.school_learning.recovery.inventory import SCHOOL, STORE, readonly
from deeptutor.school_learning.storage import database
from tests.school_learning.assignment_fixtures import material
from tests.school_learning.integration.test_assignment_routes import published


@pytest.fixture
def lesson_archive(household, tmp_path, monkeypatch):
    legacy = tuple(row for row in database.migrations() if row[0] <= 4)
    h = household
    student = h.ids["emma"]
    source = paths.SYSTEM_ROOT.parent
    key = Fernet.generate_key()
    archive, policy = tmp_path / "archive", tmp_path / "policy"
    with monkeypatch.context() as old:
        old.setattr(database, "migrations", lambda: legacy)
        h.grant("alex")
        assert (
            h.as_user("admin")
            .put(
                f"/admin/links/{h.ids['alex']}/{student}",
                json={"permissions": ["assign_materials", "manage_learning_time"]},
            )
            .is_success
        )
        book = material(h, old, start=42, end=43)
        task = published(h, book)
        now = database.now().isoformat()
        with database.transaction() as db:
            assert db.execute("PRAGMA user_version").fetchone()[0] == 4
            db.execute(
                """INSERT INTO school_lesson_sessions
                (session_id,student_id,assignment_id,scope_version,objective_id,kind,plan,created_at,updated_at)
                SELECT 'session',?,assignment_id,?,objective_id,'normal','["recall","recall","explain"]',?,?
                FROM school_assignment_objectives WHERE assignment_id=?""",
                (student, task["scope_version"], now, now, task["assignment_id"]),
            )
            for position, exercise in enumerate(("attempted", "correction", "draft")):
                db.execute(
                    """INSERT INTO school_exercises
                    (exercise_id,session_id,position,problem_id,problem,page_id,revision,draft,updated_at)
                    VALUES(?,'session',?,?,'{}',?,?,'{"answer":"1/4"}',?)""",
                    (
                        exercise,
                        position,
                        exercise,
                        book.pages[0].page_id,
                        book.pages[0].revision,
                        now,
                    ),
                )
            # A correction can outlive the original answer under a short retention period.
            for attempt, exercise, original in (
                ("one", "attempted", None),
                ("two", "attempted", "one"),
                ("three", "correction", "expired"),
            ):
                db.execute(
                    """INSERT INTO school_lesson_attempts
                    (attempt_id,exercise_id,submission_id,digest,response,outcome,correction_of,created_at)
                    VALUES(?,?,?,'hash','{}','{}',?,?)""",
                    (attempt, exercise, attempt, original, now),
                )
            db.execute(
                """INSERT INTO school_help_turns
                (turn_id,exercise_id,submission_id,action,status,created_at)
                VALUES('hint','attempted','help','explain','completed',?)""",
                (now,),
            )
        backup(source, archive, key, [], kind="upgrade")
        receipt = capture(source, policy, key)
    return source, archive, key, policy, receipt


def test_v4_retained_rows_survive_additive_migration_and_restarts(lesson_archive, tmp_path):
    source, archive, key, policy, receipt = lesson_archive
    target = tmp_path / "candidate"
    report = restore(archive, target, key, policy, receipt, upgrade=True)
    assert report.version == database.migrations()[-1][0]
    with closing(readonly(target / "data" / STORE)) as db:
        assert dict(db.execute("SELECT exercise_id,first_attempt_id FROM school_exercises")) == {
            "attempted": "one",
            "correction": "expired",
            "draft": None,
        }
        assert db.execute("SELECT delivered FROM school_help_turns").fetchone()[0] == 0
        assert db.execute("SELECT COUNT(*) FROM school_lesson_attempts").fetchone()[0] == 3
        assert (
            db.execute("SELECT draft FROM school_exercises WHERE exercise_id='draft'").fetchone()[0]
            == '{"answer":"1/4"}'
        )
    with closing(readonly(source / STORE)) as original:
        assert original.execute("PRAGMA user_version").fetchone()[0] == 4
        assert not original.execute(
            "SELECT 1 FROM pragma_table_info('school_exercises') WHERE name='first_attempt_id'"
        ).fetchone()


@pytest.mark.parametrize(
    "damage",
    [
        "UPDATE school_exercises SET draft='{}';",
        "DELETE FROM school_lesson_attempts WHERE attempt_id='two';",
        """INSERT INTO school_help_turns(turn_id,exercise_id,submission_id,action,status,created_at)
           SELECT 'duplicate',exercise_id,'repeated',action,status,created_at FROM school_help_turns;""",
        "ALTER TABLE school_exercises RENAME COLUMN draft TO changed;",
        "ALTER TABLE school_help_events RENAME TO other_events;",
        "UPDATE school_help_turns SET delivered=1;",
        "UPDATE school_exercises SET first_attempt_id='two' WHERE exercise_id='attempted';",
        "UPDATE school_exercises SET first_attempt_id='wrong' WHERE exercise_id='draft';",
        "UPDATE school_exercises SET first_attempt_id=NULL WHERE exercise_id='correction';",
    ],
)
def test_changed_original_data_or_incorrect_backfill_stays_quarantined(
    lesson_archive, tmp_path, monkeypatch, damage
):
    _, archive, key, policy, receipt = lesson_archive
    target = tmp_path / "damaged"
    scripts = database.migrations()
    monkeypatch.setattr(database, "migrations", lambda: (*scripts, (scripts[-1][0] + 1, damage)))
    with pytest.raises(RecoveryError, match="School migration"):
        restore(archive, target, key, policy, receipt, upgrade=True)
    assert (target / "data" / SCHOOL / "quarantine").is_file()
