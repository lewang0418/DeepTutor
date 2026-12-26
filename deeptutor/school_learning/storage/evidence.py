"""Transactional school assessment records and the pilot's pending observations."""

from datetime import datetime, timezone
from sqlite3 import Connection

from deeptutor.school_learning.domain.evidence import Evidence, TeachingRecord


def timestamp(when: datetime) -> str:
    return when.astimezone(timezone.utc).isoformat(timespec="microseconds")


def append(db: Connection, fact: Evidence) -> bool:
    values = fact.model_dump()
    values["assessed_at"] = timestamp(fact.assessed_at)
    cursor = db.execute(
        """INSERT INTO school_evidence (
            attempt_id, student_id, assignment_id, scope_version, objective_id,
            session_id, problem_id, assessed_at, rubric_version, kind, family,
            difficulty, label, correct, reasoning, translated, helped, observed,
            teaching, misconception, correction_of
        ) VALUES (
            :attempt_id, :student_id, :assignment_id, :scope_version, :objective_id,
            :session_id, :problem_id, :assessed_at, :rubric_version, :kind, :family,
            :difficulty, :label, :correct, :reasoning, :translated, :helped, :observed,
            :teaching, :misconception, :correction_of
        ) ON CONFLICT(attempt_id) DO NOTHING""",
        values,
    )
    return cursor.rowcount == 1


def history(db: Connection, student_id: str, since: datetime) -> list[Evidence]:
    rows = db.execute(
        """SELECT attempt_id, student_id, assignment_id, scope_version, objective_id,
                  session_id, problem_id, assessed_at, rubric_version, kind, family,
                  difficulty, label, correct, reasoning, translated, helped, observed,
                  teaching, misconception, correction_of
           FROM school_evidence WHERE student_id=? AND assessed_at>?
           ORDER BY assessed_at, sequence""",
        (student_id, timestamp(since)),
    )
    return [Evidence.model_validate(dict(row)) for row in rows]


def record_teaching(
    db: Connection, student_id: str, attempt_id: str, teaching: TeachingRecord
) -> None:
    db.execute(
        """UPDATE school_evidence SET teaching=?
           WHERE student_id=? AND attempt_id=? AND observed=1 AND correction_of IS NULL""",
        (teaching, student_id, attempt_id),
    )


def request_observation(
    db: Connection,
    student_id: str,
    assignment_id: str,
    scope_version: int,
    parent_id: str,
    when: datetime,
) -> None:
    db.execute(
        """INSERT INTO school_observation_requests
              (student_id, assignment_id, scope_version, parent_id, requested_at)
           VALUES (?, ?, ?, ?, ?)
           ON CONFLICT(student_id, assignment_id) DO UPDATE SET
             scope_version=excluded.scope_version,
             parent_id=excluded.parent_id,
             requested_at=excluded.requested_at""",
        (student_id, assignment_id, scope_version, parent_id, timestamp(when)),
    )


def observers(
    db: Connection, student_id: str, since: datetime, through: datetime
) -> dict[tuple[str, int], str]:
    rows = db.execute(
        """SELECT assignment_id, scope_version, parent_id FROM school_observation_requests
           WHERE student_id=? AND requested_at>? AND requested_at<=?""",
        (student_id, timestamp(since), timestamp(through)),
    )
    return {(row["assignment_id"], row["scope_version"]): row["parent_id"] for row in rows}


def cancel_observation(db: Connection, student_id: str, assignment_id: str) -> None:
    db.execute(
        "DELETE FROM school_observation_requests WHERE student_id=? AND assignment_id=?",
        (student_id, assignment_id),
    )


def retire(db: Connection, student_id: str, before: datetime) -> None:
    args = (student_id, timestamp(before))
    db.execute("DELETE FROM school_evidence WHERE student_id=? AND assessed_at<=?", args)
    db.execute(
        "DELETE FROM school_observation_requests WHERE student_id=? AND requested_at<=?", args
    )


def clear_reasoning(db: Connection, student_id: str) -> None:
    db.execute(
        """UPDATE school_evidence SET misconception=NULL, reasoning=NULLIF(reasoning, 0)
           WHERE student_id=? AND (misconception IS NOT NULL OR reasoning=0)""",
        (student_id,),
    )
