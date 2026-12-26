"""One row per recognition, committed with its validated academic outcome."""

from dataclasses import dataclass
from datetime import datetime
from sqlite3 import Connection

from deeptutor.school_learning.domain.rewards import Award, AwardKind
from deeptutor.school_learning.storage.evidence import timestamp


@dataclass(frozen=True)
class SavedAward:
    award: Award
    assignment_id: str
    scope_version: int
    expiring: bool


def earned(
    db: Connection, student_id: str, before: datetime, objective_id: str | None = None
) -> dict[tuple[str, AwardKind], SavedAward]:
    """An award also expires if its earlier support or corrected answer expires."""
    rows = db.execute(
        """SELECT r.objective_id,r.kind,r.attempt_id,r.supported_by,e.assignment_id,
                  e.scope_version, (e.assessed_at<=:cutoff OR supported.assessed_at<=:cutoff
                                    OR original.assessed_at<=:cutoff) AS expiring
           FROM school_rewards r JOIN school_evidence e ON e.attempt_id=r.attempt_id
           LEFT JOIN school_evidence supported ON supported.attempt_id=r.supported_by
           LEFT JOIN school_evidence original
               ON original.attempt_id=COALESCE(e.correction_of,supported.correction_of)
           WHERE r.student_id=:student AND (:objective IS NULL OR r.objective_id=:objective)""",
        {"student": student_id, "cutoff": timestamp(before), "objective": objective_id},
    )
    return {
        (row["objective_id"], row["kind"]): SavedAward(
            Award(row["kind"], row["attempt_id"], row["supported_by"]),
            row["assignment_id"],
            row["scope_version"],
            bool(row["expiring"]),
        )
        for row in rows
    }


def relink(db: Connection, student_id: str, objective_id: str, award: Award) -> None:
    db.execute(
        """UPDATE school_rewards SET attempt_id=?,supported_by=?
           WHERE student_id=? AND objective_id=? AND kind=?
           AND (attempt_id<>? OR supported_by IS NOT ?)""",
        (
            award.attempt_id,
            award.supported_by,
            student_id,
            objective_id,
            award.kind,
            award.attempt_id,
            award.supported_by,
        ),
    )


def reconcile(
    db: Connection,
    student_id: str,
    objective_id: str,
    current: dict[AwardKind, Award],
    active_attempts: set[str],
    before: datetime,
) -> list[Award]:
    """Only a new award in retained history may announce a celebration.

    A parent can resolve or invalidate observed independence after submission.
    Correct the evidence link if a different attempt qualifies in the same scope.
    """
    prior = earned(db, student_id, before, objective_id)
    for (_, kind), saved in prior.items():
        if kind not in current and saved.award.attempt_id in active_attempts:
            db.execute(
                "DELETE FROM school_rewards WHERE student_id=? AND objective_id=? AND kind=?",
                (student_id, objective_id, kind),
            )
    granted = []
    for award in current.values():
        key = (student_id, objective_id, award.kind)
        created = db.execute(
            """INSERT INTO school_rewards(student_id,objective_id,kind,attempt_id,supported_by,xp)
               VALUES (?,?,?,?,?,?) ON CONFLICT(student_id,objective_id,kind) DO NOTHING""",
            (*key, award.attempt_id, award.supported_by, award.xp),
        )
        if not created.rowcount:
            relink(db, student_id, objective_id, award)
        # A stale row may still exist between expiry and the next cleanup.
        # The caller only announces an award on its own newly submitted attempt.
        if created.rowcount or prior[(objective_id, award.kind)].expiring:
            granted.append(award)
    return granted
