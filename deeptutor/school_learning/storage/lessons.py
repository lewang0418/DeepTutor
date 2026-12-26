"""SQLite access to school exercises. All calls use the enclosing school transaction."""

import sqlite3

from ..contracts.assignments import ScopedSource
from ..contracts.lessons import LessonAnswer, LessonOutcome, LessonSubmission
from ..errors import SchoolError
from ..lessons.mathematics import Problem
from ..security import privacy
from . import database


def session(db: sqlite3.Connection, student_id: str, session_id: str) -> sqlite3.Row:
    row = db.execute(
        "SELECT * FROM school_lesson_sessions WHERE session_id=? AND student_id=?",
        (session_id, student_id),
    ).fetchone()
    if row is None:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    return row


def exercise(db: sqlite3.Connection, exercise_id: str) -> sqlite3.Row:
    row = db.execute(
        "SELECT * FROM school_exercises WHERE exercise_id=?", (exercise_id,)
    ).fetchone()
    if row is None:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    return row


def current(db: sqlite3.Connection, session_id: str) -> sqlite3.Row:
    row = db.execute(
        "SELECT * FROM school_exercises WHERE session_id=? ORDER BY position DESC LIMIT 1",
        (session_id,),
    ).fetchone()
    if row is None:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    return row


def used_problems(db: sqlite3.Connection, session_row: sqlite3.Row, *, progress: bool) -> set[str]:
    rows = db.execute(
        """SELECT e.problem_id FROM school_exercises e JOIN school_lesson_sessions s
           ON s.session_id=e.session_id WHERE s.student_id=? AND s.assignment_id=?
           AND s.objective_id=? AND s.scope_version=? AND (s.session_id=? OR ?) AND e.updated_at>?""",
        (
            session_row["student_id"],
            session_row["assignment_id"],
            session_row["objective_id"],
            session_row["scope_version"],
            session_row["session_id"],
            int(progress),
            privacy.cutoff(db, session_row["student_id"]).isoformat(),
        ),
    )
    return {row[0] for row in rows}


def insert_exercise(
    db: sqlite3.Connection, session_id: str, position: int, problem: Problem, source: ScopedSource
) -> None:
    timestamp = database.now().isoformat()
    db.execute(
        """INSERT INTO school_exercises
           (exercise_id,session_id,position,problem_id,problem,page_id,revision,updated_at)
           VALUES(?,?,?,?,?,?,?,?)""",
        (
            database.new_id(),
            session_id,
            position,
            problem.problem_id,
            problem.model_dump_json(),
            source.page_id,
            source.revision,
            timestamp,
        ),
    )
    db.execute(
        "UPDATE school_lesson_sessions SET updated_at=? WHERE session_id=?", (timestamp, session_id)
    )


def results(db: sqlite3.Connection, session_id: str, student_id: str) -> list[LessonOutcome]:
    rows = db.execute(
        """SELECT a.outcome FROM school_lesson_attempts a JOIN school_exercises e
           ON a.exercise_id=e.exercise_id WHERE e.session_id=? AND a.created_at>? ORDER BY e.position,a.rowid""",
        (session_id, privacy.cutoff(db, student_id).isoformat()),
    )
    return [LessonOutcome.model_validate_json(row[0]) for row in rows]


def repeated(
    db: sqlite3.Connection, exercise_id: str, submission_id: str, digest: str
) -> LessonOutcome | None:
    row = db.execute(
        "SELECT outcome,digest FROM school_lesson_attempts WHERE exercise_id=? AND submission_id=?",
        (exercise_id, submission_id),
    ).fetchone()
    if row is None:
        return None
    if row["digest"] != digest:
        raise SchoolError("SUBMISSION_CONFLICT", 409)
    return LessonOutcome.model_validate_json(row["outcome"])


def save(
    db: sqlite3.Connection, exercise_row: sqlite3.Row, revision: int, response: LessonAnswer
) -> None:
    timestamp = database.now().isoformat()
    updated = db.execute(
        """UPDATE school_exercises SET draft=?, draft_revision=draft_revision+1, updated_at=?
           WHERE exercise_id=? AND draft_revision=?""",
        (response.model_dump_json(), timestamp, exercise_row["exercise_id"], revision),
    )
    if not updated.rowcount:
        raise SchoolError("DRAFT_CONFLICT", 409)
    db.execute(
        "UPDATE school_lesson_sessions SET updated_at=? WHERE session_id=?",
        (timestamp, exercise_row["session_id"]),
    )


def store_attempt(
    db: sqlite3.Connection,
    request: LessonSubmission,
    digest: str,
    response: LessonAnswer,
    outcome: LessonOutcome,
) -> None:
    db.execute(
        """INSERT INTO school_lesson_attempts
           (attempt_id,exercise_id,submission_id,digest,response,outcome,correction_of,created_at)
           VALUES(?,?,?,?,?,?,?,?)""",
        (
            outcome.attempt_id,
            outcome.exercise_id,
            request.submission_id,
            digest,
            response.model_dump_json(),
            outcome.model_dump_json(),
            outcome.correction_of,
            database.now().isoformat(),
        ),
    )
