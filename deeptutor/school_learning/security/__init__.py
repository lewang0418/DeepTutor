"""Resolve authority against current local accounts on every operation."""

import json
from sqlite3 import Connection, Row

from deeptutor.multi_user import guardians, identity
from deeptutor.school_learning.contracts.family import SchoolChild
from deeptutor.school_learning.contracts.family import Settings as Settings
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage import database

from .privacy import cleanup, recent_events, record_event, settings, suggest_diagram

__all__ = [
    "SCHOOL_PERMISSIONS",
    "PERMISSIONS",
    "account",
    "audit",
    "child",
    "children",
    "effective_permissions",
    "require_authority",
    "require_student",
    "require_parent",
    "require_processing",
    "Settings",
    "cleanup",
    "recent_events",
    "record_event",
    "settings",
    "suggest_diagram",
]


def account(user_id: str, preset: str) -> str:
    record = identity.get_user_by_id(user_id)
    if (
        record is None
        or record[1].get("disabled")
        or record[1].get("role") != "user"
        or record[1].get("preset") != preset
    ):
        raise SchoolError("ACCESS_DENIED")
    return record[0]


def require_authority(db: Connection, parent_id: str) -> None:
    account(parent_id, "standard")
    if not db.execute("SELECT 1 FROM school_parents WHERE parent_id=?", (parent_id,)).fetchone():
        raise SchoolError("ACCESS_DENIED")


def require_student(db: Connection, student_id: str) -> None:
    account(student_id, "learner")
    for table, condition in (
        ("school_deletions", "pending=1"),
        ("school_provisioning", "completed=0"),
    ):
        if db.execute(
            f"SELECT 1 FROM {table} WHERE student_id=? AND {condition}", (student_id,)
        ).fetchone():
            raise SchoolError("ACCESS_DENIED")
    if not db.execute("SELECT 1 FROM school_students WHERE student_id=?", (student_id,)).fetchone():
        db.execute("INSERT INTO school_students(student_id) VALUES(?)", (student_id,))


def audit(db: Connection, actor: str, target: str, action: str) -> None:
    db.execute(
        "INSERT INTO school_audit VALUES(?,?,?,?,?)",
        (database.new_id(), actor, target, action, database.now().isoformat()),
    )


SCHOOL_PERMISSIONS = frozenset(
    {
        "manage_learning_profile",
        "manage_learning_time",
        "manage_data_retention",
        "manage_external_processing",
        "manage_student_data",
    }
)
PERMISSIONS = SCHOOL_PERMISSIONS | guardians.GUARDIAN_PERMISSIONS


def effective_permissions(row: Row) -> set[str]:
    link = guardians.relationship_by_id(row["relationship_id"])
    if (
        not link
        or link["revoked_at"]
        or link["guardian_user_id"] != row["parent_id"]
        or link["learner_user_id"] != row["student_id"]
    ):
        return set()
    return set(json.loads(row["permissions"])) & (SCHOOL_PERMISSIONS | set(link["permissions"]))


def child(db: Connection, parent_id: str, student_id: str) -> SchoolChild:
    require_authority(db, parent_id)
    row = db.execute(
        "SELECT * FROM school_links WHERE parent_id=? AND student_id=?", (parent_id, student_id)
    ).fetchone()
    if (
        row
        and db.execute(
            "SELECT 1 FROM school_grant_sync WHERE relationship_id=?", (row["relationship_id"],)
        ).fetchone()
    ):
        raise SchoolError("ACCESS_DENIED")
    permissions = effective_permissions(row) if row else set()
    if not permissions:
        raise SchoolError("ACCESS_DENIED")
    name = account(student_id, "learner")
    return SchoolChild(student_id=student_id, name=name, permissions=sorted(permissions))


def require_parent(
    db: Connection, parent_id: str, student_id: str, permission: str, *, removal: bool = False
) -> None:
    record = child(db, parent_id, student_id)
    if permission not in record.permissions:
        raise SchoolError("ACCESS_DENIED")
    if not removal:
        require_student(db, student_id)
    if permission in guardians.GUARDIAN_PERMISSIONS and not guardians.guardian_can_access(
        parent_id, student_id, permission
    ):
        raise SchoolError("ACCESS_DENIED")


def children(db: Connection, parent_id: str) -> list[SchoolChild]:
    require_authority(db, parent_id)
    permitted = []
    for row in db.execute(
        "SELECT student_id FROM school_links WHERE parent_id=? ORDER BY student_id", (parent_id,)
    ):
        try:
            permitted.append(child(db, parent_id, row["student_id"]))
        except SchoolError as error:
            if error.code != "ACCESS_DENIED":
                raise
    return sorted(permitted, key=lambda entry: entry.name.casefold())


def require_processing(db: Connection, student_id: str, purpose: str, provider: str) -> None:
    from .providers import authorized_config, host

    if host(authorized_config(db, student_id, purpose)) != provider:
        raise SchoolError("PROCESSING_DENIED")
