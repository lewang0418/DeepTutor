"""Lease transitions. Call with an immediate transaction for every mutation."""

from datetime import timedelta
import sqlite3

from deeptutor.school_learning.storage import database

LEASE_SECONDS = 180


def due(db: sqlite3.Connection, limit: int) -> list[str]:
    stamp = database.now().isoformat()
    rows = db.execute(
        """SELECT import_id FROM school_imports WHERE status='queued'
           OR (status='retry' AND next_attempt<=?) OR (status='working' AND lease_until<=?)
           ORDER BY created_at LIMIT ?""",
        (stamp, stamp, limit),
    )
    return [row[0] for row in rows]


def acquire(db: sqlite3.Connection, job: sqlite3.Row, token: str) -> bool:
    current = database.now()
    stamp = current.isoformat()
    if job["status"] == "working" and job["lease_until"] <= stamp:
        if job["dispatching"] or job["attempts"] >= 3:
            status = "reconcile" if job["dispatching"] else "failed"
            db.execute(
                """UPDATE school_imports SET status=?,error='INTERRUPTED',owner=NULL,lease_until=NULL
                   WHERE import_id=? AND status='working' AND lease_until<=?""",
                (status, job["import_id"], stamp),
            )
            return False
    return (
        db.execute(
            """UPDATE school_imports SET owner=?, lease_until=?,status='working',attempts=attempts+1,
           error=NULL, next_attempt=NULL WHERE import_id=? AND attempts<3 AND
           (status='queued' OR (status='retry' AND next_attempt<=?) OR
           (status='working' AND lease_until<=? AND NOT dispatching))""",
            (
                token,
                (current + timedelta(seconds=LEASE_SECONDS)).isoformat(),
                job["import_id"],
                stamp,
                stamp,
            ),
        ).rowcount
        == 1
    )


def renew(db: sqlite3.Connection, import_id: str, token: str, dispatch: bool = False) -> bool:
    current = database.now()
    return (
        db.execute(
            """UPDATE school_imports SET lease_until=?,dispatching=max(dispatching,?)
           WHERE import_id=? AND owner=? AND status='working' AND lease_until>?""",
            (
                (current + timedelta(seconds=LEASE_SECONDS)).isoformat(),
                dispatch,
                import_id,
                token,
                current.isoformat(),
            ),
        ).rowcount
        == 1
    )


def finish(
    db: sqlite3.Connection, import_id: str, token: str, status: str, error: str | None = None
) -> bool:
    current = database.now()
    return (
        db.execute(
            """UPDATE school_imports SET status=?,error=?,owner=NULL,lease_until=NULL,
           next_attempt=CASE WHEN ?='retry' THEN ? END
           WHERE import_id=? AND owner=? AND status='working' AND lease_until>?""",
            (
                status,
                error,
                status,
                (current + timedelta(seconds=5)).isoformat(),
                import_id,
                token,
                current.isoformat(),
            ),
        ).rowcount
        == 1
    )


def reconcile(db: sqlite3.Connection, import_id: str) -> bool:
    # Continue the local review only. Acknowledging an unknown dispatch must
    # never send the image to a provider again, including after a worker crash.
    return (
        db.execute(
            """UPDATE school_imports SET local_only=1,dispatching=0,error=NULL,
           status=CASE WHEN EXISTS (SELECT 1 FROM school_pages WHERE import_id=?) THEN 'review'
           WHEN attempts<3 THEN 'queued' ELSE 'failed' END
           WHERE import_id=? AND status='reconcile'""",
            (import_id, import_id),
        ).rowcount
        == 1
    )
