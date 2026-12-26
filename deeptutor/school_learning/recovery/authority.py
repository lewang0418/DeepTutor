"""Check revocable source permissions before admitting a recovered household."""

import hashlib
import json
from pathlib import Path
from sqlite3 import Connection

from deeptutor.school_learning.domain import learning_time
from deeptutor.school_learning.storage import database, textbooks

from .inventory import check


def host_controls(data: Path) -> dict[str, str]:
    files = [
        data / relative
        for relative in (
            "system/auth/auth_secret",
            "user/auth_secret",
            "user/settings/auth.json",
            "user/auth_users.json",
        )
    ]
    files.extend((data / "system/grants").glob("*.json"))
    result = {}
    for file in files:
        check(not file.is_symlink())
        if file.is_file():
            result[file.relative_to(data).as_posix()] = hashlib.sha256(
                file.read_bytes()
            ).hexdigest()
    return result


# Opaque digests suffice to identify a withdrawn or changed authority. Never copy
# textbook contents, answers or provider input into the separate decision file.
_ACCESS = {
    "school_students": "student_id,preferences",
    "school_pages": "page_id,book_id,revision,verified,discarded,checksum",
    "school_assignments": "assignment_id,student_id,version,scope_version,relationship_id,status",
    "school_imports": "import_id,book_id,status,dispatching",
}


def tables(db: Connection) -> set[str]:
    return {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def access(db: Connection) -> list[str]:
    names = tables(db)
    return [
        hashlib.sha256(json.dumps([table, *r]).encode()).hexdigest()
        for table, fields in _ACCESS.items()
        if table in names
        for r in db.execute(f"SELECT {fields} FROM {table}")
    ]


def usage(db: Connection) -> dict[str, tuple[str, int, bool]]:
    if "school_activity_days" not in tables(db):
        return {}
    return learning_time.current_usage(db)


def _verify_textbooks(db: Connection) -> None:
    """Compare retained material with its original receipt, without rendering it."""
    check(database.in_offline_copy())
    # Completed imports are viewed through their page images. Only a job that
    # can still render pages needs its raw upload, including a local retry after
    # reconciling an interrupted provider request.
    rows = db.execute(
        """SELECT b.student_id,p.image_key,p.checksum
             FROM school_pages p JOIN school_books b USING(book_id)
            WHERE NOT p.discarded
            UNION ALL
           SELECT b.student_id,i.import_id,i.checksum
             FROM school_imports i JOIN school_books b USING(book_id)
            WHERE i.status='queued' OR (
                  i.status='reconcile' AND i.attempts<3
                  AND NOT EXISTS(SELECT 1 FROM school_pages p WHERE p.import_id=i.import_id))"""
    )
    for student_id, key, expected in rows:
        path = textbooks.asset(textbooks.material_dir(student_id), key)
        check(path.is_file() and path.stat().st_size, "Required textbook material is missing")
        with path.open("rb") as stream:
            check(
                hashlib.file_digest(stream, "sha256").hexdigest() == expected,
                "Restored textbook material does not match the stored checksum",
            )


def verify(db: Connection, state: dict) -> None:
    check(
        set(access(db)).issubset(state["access"]),
        "Learner settings or material permissions changed. Use a current household backup.",
    )
    names = tables(db)
    if "school_imports" in names:
        # Never resume a possibly dispatched operation. Undispatched work may be
        # reviewed locally even if the parent approves a provider again later.
        db.execute("""UPDATE school_imports SET local_only=1,owner=NULL,lease_until=NULL,
          status=CASE WHEN dispatching OR attempts>=3 THEN 'reconcile' ELSE 'queued' END
          WHERE status IN ('queued','retry','working')""")
        _verify_textbooks(db)
    if "school_activity_days" not in names:
        return
    db.execute("DELETE FROM school_activity_devices")
    db.execute("DELETE FROM school_activity_clock")
    for assignment_id, (day, used, continued) in state["usage"].items():
        if day != learning_time.local_today().isoformat():
            continue
        db.execute(
            """INSERT INTO school_activity_days(assignment_id,day,used_ms,continued)
         SELECT assignment_id,?,?,? FROM school_assignments WHERE assignment_id=?
         ON CONFLICT(assignment_id,day) DO UPDATE SET
         used_ms=max(used_ms,excluded.used_ms),continued=max(continued,excluded.continued)""",
            (day, used, continued, assignment_id),
        )
