"""Student data stays unavailable until active records and owned files are removed."""

import logging
from pathlib import Path
from sqlite3 import Connection

from deeptutor.school_learning.contracts.family import (
    RemovalStatus,
    SchoolCorrection,
    SchoolData,
    SchoolEvent,
    SchoolRemoval,
)
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.security import audit, privacy, require_parent
from deeptutor.school_learning.storage import database

logger = logging.getLogger(__name__)
RIGHT = "manage_student_data"


def status(db: Connection, student_id: str) -> RemovalStatus:
    marker = db.execute(
        "SELECT * FROM school_deletions WHERE student_id=?", (student_id,)
    ).fetchone()
    return RemovalStatus(
        previous=marker["deleted_at"] if marker else None,
        pending=bool(marker and marker["pending"]),
    )


def inspect(actor: str, student_id: str) -> SchoolData:
    with database.transaction(write=False) as db:
        require_parent(db, actor, student_id, RIGHT, removal=True)
        state = status(db, student_id)
        return SchoolData(
            **state.model_dump(),
            preferences=None if state.pending else privacy.preferences(db, student_id),
            events=[]
            if state.pending
            else [SchoolEvent.model_validate(row) for row in privacy.recent_events(db, student_id)],
        )


def correct(actor: str, student_id: str, body: SchoolCorrection) -> SchoolCorrection:
    with database.transaction() as db:
        require_parent(db, actor, student_id, RIGHT)
        profile = privacy.preferences(db, student_id)
        profile.age = body.age
        db.execute(
            "UPDATE school_students SET preferences=?, revision=revision+1 WHERE student_id=?",
            (profile.model_dump_json(), student_id),
        )
        audit(db, actor, student_id, "correct_age")
    return body


def erase_records(db: Connection, student_id: str, stamp: str) -> None:
    # Preserve account links and collection restrictions. Foreign keys remove all
    # dependent academic data and consents, including queued jobs and projections.
    links = db.execute("SELECT * FROM school_links WHERE student_id=?", (student_id,)).fetchall()
    student = db.execute(
        "SELECT controls,revision FROM school_students WHERE student_id=?", (student_id,)
    ).fetchone()
    db.execute("DELETE FROM school_students WHERE student_id=?", (student_id,))
    db.execute("DELETE FROM school_provisioning WHERE student_id=?", (student_id,))
    if student:
        db.execute(
            "INSERT INTO school_students(student_id,controls,revision) VALUES(?,?,?)",
            (student_id, student["controls"], student["revision"] + 1),
        )
        db.executemany(
            """INSERT INTO school_links(parent_id,student_id,relationship_id,permissions,original_permissions)
                        VALUES(:parent_id,:student_id,:relationship_id,:permissions,:original_permissions)""",
            [dict(link) for link in links],
        )
    db.execute(
        """INSERT INTO school_deletions VALUES(?,?,1)
        ON CONFLICT(student_id) DO UPDATE SET deleted_at=excluded.deleted_at, pending=1""",
        (student_id, stamp),
    )


def remove_assets(directory: Path) -> None:
    if not directory.exists():
        return
    for entry in directory.iterdir():
        if entry.is_symlink() or entry.is_file():
            entry.unlink(missing_ok=True)
        elif entry.is_dir():
            remove_assets(entry)
        else:
            raise OSError("Unrecognised protected asset")
    directory.rmdir()


def finish(db: Connection, student_id: str) -> RemovalStatus:
    state = status(db, student_id)
    if state.pending:
        try:
            remove_assets(database.asset_dir(student_id))
        except OSError:
            # Keep the committed marker for the next maintenance pass.
            return state
        db.execute("UPDATE school_deletions SET pending=0 WHERE student_id=?", (student_id,))
    return status(db, student_id)


def remove(actor: str, student_id: str, request: SchoolRemoval) -> RemovalStatus:
    with database.transaction() as db:
        require_parent(db, actor, student_id, RIGHT, removal=True)
        state = status(db, student_id)
        if not state.pending and request.previous == state.previous:
            erase_records(db, student_id, database.now().isoformat())
            audit(db, actor, student_id, "remove_school_data")
    # Keep retries safe even when the file system fails after the SQL commit.
    with database.transaction() as db:
        return finish(db, student_id)


def maintain() -> None:
    with database.transaction(write=False) as db:
        ids = [row[0] for row in db.execute("SELECT student_id FROM school_students")]
    deferred = 0
    for student_id in ids:
        try:
            with database.transaction() as db:
                if not db.execute(
                    "SELECT 1 FROM school_students WHERE student_id=?", (student_id,)
                ).fetchone():
                    continue
                if finish(db, student_id).pending:
                    deferred += 1
                    continue
                privacy.cleanup(db, student_id)
        except (OSError, SchoolError):
            # Roll back this child's transaction before moving on. Offline
            # verification calls cleanup directly and must still fail closed.
            deferred += 1
    if deferred:
        logger.warning(
            "School cleanup deferred for %d %s. Check private storage.",
            deferred,
            "learner" if deferred == 1 else "learners",
        )
