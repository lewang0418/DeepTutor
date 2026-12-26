"""SQLite access to school exercises. All calls use the enclosing school transaction."""

import json
import sqlite3

from ..contracts.assignments import ScopedSource
from ..contracts.lessons import LessonAnswer, LessonOutcome, LessonSubmission
from ..errors import SchoolError
from ..lessons.coaching import adjust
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
    return {row[0] for row in rows} | {
        row[0]
        for row in db.execute(
            "SELECT problem_id FROM school_lesson_variants WHERE session_id=? AND issued_at>?",
            (session_row["session_id"], privacy.cutoff(db, session_row["student_id"]).isoformat()),
        )
    }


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
        "UPDATE school_exercises SET first_attempt_id=COALESCE(first_attempt_id,?) WHERE exercise_id=?",
        (outcome.correction_of or outcome.attempt_id, outcome.exercise_id),
    )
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


def guidance(db: sqlite3.Connection, session_id: str) -> sqlite3.Row | None:
    return db.execute(
        "SELECT * FROM school_lesson_guidance WHERE session_id=?", (session_id,)
    ).fetchone()


def continue_practice(db: sqlite3.Connection, session_row: sqlite3.Row) -> None:
    """Carry a qualifying miss into a new recommended practice on the same active goal."""
    db.execute(
        """INSERT INTO school_lesson_guidance(session_id,last_error,last_error_at,updated_at)
        SELECT ?,g.last_error,g.last_error_at,g.updated_at
        FROM school_lesson_guidance g JOIN school_lesson_sessions s USING(session_id)
        WHERE s.student_id=? AND s.assignment_id=? AND s.objective_id=? AND s.scope_version=?
           AND s.kind IN ('normal','practice') AND s.finished=1
        ORDER BY g.updated_at DESC, g.rowid DESC LIMIT 1""",
        (
            session_row["session_id"],
            session_row["student_id"],
            session_row["assignment_id"],
            session_row["objective_id"],
            session_row["scope_version"],
        ),
    )


def plan_follow_up(
    db: sqlite3.Connection,
    session_row: sqlite3.Row,
    exercise_row: sqlite3.Row,
    problem: Problem,
    outcome: LessonOutcome,
) -> None:
    plan = json.loads(session_row["plan"])
    outcome.total = len(plan)
    if session_row["kind"] not in ("normal", "practice"):
        # A scheduled assessment has a fixed item count and a separate review policy.
        return
    sid = session_row["session_id"]
    state = guidance(db, sid)
    if state and state["planned_after"] == outcome.exercise_id:
        # Revising a response cannot insert a second follow-up or bypass a step down.
        outcome.next_step = state["step"]
        return
    current_error = state["last_error"] if state else None
    adjustment = adjust(current_error, problem, outcome, observed=bool(session_row["observed"]))
    timestamp = database.now().isoformat()
    error_at = (
        (state["last_error_at"] if state and adjustment.error == current_error else timestamp)
        if adjustment.error
        else None
    )
    if adjustment.follow:
        position = exercise_row["position"] + 1
        if position == len(plan) or plan[position] != adjustment.follow:
            plan.insert(position, adjustment.follow)
            db.execute(
                "UPDATE school_lesson_sessions SET plan=? WHERE session_id=?",
                (json.dumps(plan), sid),
            )
        outcome.next_step = adjustment.step
        outcome.total = len(plan)
    db.execute(
        """INSERT INTO school_lesson_guidance
           (session_id,difficulty,last_error,last_error_at,planned_after,step,updated_at)
           VALUES(?,?,?,?,?,?,?) ON CONFLICT(session_id) DO UPDATE SET
             difficulty=excluded.difficulty, last_error=excluded.last_error,
             last_error_at=excluded.last_error_at, planned_after=excluded.planned_after,
             step=excluded.step, updated_at=excluded.updated_at""",
        (
            sid,
            adjustment.difficulty,
            adjustment.error,
            error_at,
            outcome.exercise_id if adjustment.step else None,
            adjustment.step,
            timestamp,
        ),
    )
