"""Link household accounts without creating a second credential store."""

import json
from sqlite3 import Connection, Row

from deeptutor.multi_user import grants, guardians, identity
from deeptutor.school_learning.contracts.family import SchoolChild, SchoolLink
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.security import (
    PERMISSIONS,
    SCHOOL_PERMISSIONS,
    account,
    audit,
    child,
    effective_permissions,
    require_authority,
    require_student,
)
from deeptutor.school_learning.storage.database import transaction
from deeptutor.services.auth import hash_password, verify_password

# No usable login until both the restricted learner grant and creator link exist.
_PENDING = "!awaiting-activation"
_CREATOR = SCHOOL_PERMISSIONS | {"assign_materials", "view_reports"}


def links() -> list[SchoolLink]:
    with transaction(write=False) as db:
        return [
            SchoolLink(
                parent_id=row["parent_id"], student_id=row["student_id"], permissions=sorted(rights)
            )
            for row in db.execute(
                "SELECT * FROM school_links WHERE relationship_id NOT IN (SELECT relationship_id FROM school_grant_sync)"
            )
            if (rights := effective_permissions(row))
        ]


def _sync(db: Connection, record: Row) -> None:
    uid = record["relationship_id"]
    operation = db.execute(
        "SELECT * FROM school_grant_sync WHERE relationship_id=?", (uid,)
    ).fetchone()
    if not operation:
        return
    require_authority(db, record["parent_id"])
    require_student(db, record["student_id"])
    grant = guardians.relationship_by_id(uid)
    if (
        not grant
        or grant["revoked_at"]
        or grant["guardian_user_id"] != record["parent_id"]
        or grant["learner_user_id"] != record["student_id"]
    ):
        raise SchoolError("LINK_CONFLICT", 409)
    intended = set(json.loads(operation["intended"]))
    if set(grant["permissions"]) != intended:
        try:
            guardians.update_guardian_permissions(
                uid, intended, expected=set(json.loads(operation["previous"]))
            )
        except ValueError:
            raise SchoolError("LINK_CONFLICT", 409) from None
    db.execute("DELETE FROM school_grant_sync WHERE relationship_id=?", (uid,))


def reconcile_links() -> None:
    with transaction() as db:
        pending = db.execute(
            "SELECT l.* FROM school_links l JOIN school_grant_sync USING (relationship_id)"
        ).fetchall()
        for record in pending:
            try:
                _sync(db, record)
            except SchoolError:
                # Only a new administrator decision can resolve a conflicting grant.
                continue


def _active_child(db: Connection, parent_id: str, student_id: str) -> SchoolChild:
    row = db.execute(
        "SELECT * FROM school_links WHERE parent_id=? AND student_id=?", (parent_id, student_id)
    ).fetchone()
    if row:
        _sync(db, row)
    return child(db, parent_id, student_id)


def _link(
    db: Connection, parent_id: str, student_id: str, permissions: set[str], *, creator: bool = False
) -> None:
    """Retain pre-existing host grants. School-only grants confer no host privileges."""
    record = db.execute(
        "SELECT * FROM school_links WHERE parent_id=? AND student_id=?", (parent_id, student_id)
    ).fetchone()
    active = guardians.list_relationships(guardian_user_id=parent_id, learner_user_id=student_id)
    if len(active) > 1:
        raise SchoolError("LINK_CONFLICT", 409)
    upstream = permissions & guardians.GUARDIAN_PERMISSIONS
    original = None
    if active:
        link = active[0]
        previous = set(link["permissions"])
        if record and record["relationship_id"] == link["id"]:
            original = record["original_permissions"]
            previous_school = set(json.loads(record["permissions"]))
            pending = db.execute(
                "SELECT previous FROM school_grant_sync WHERE relationship_id=?", (link["id"],)
            ).fetchone()
            if pending:
                previous_school.update(json.loads(pending["previous"]))
            keep = (previous - set(previous_school)) | (
                set(json.loads(original or "[]")) & previous
            )
            if keep or original is not None:
                original = json.dumps(sorted(keep))
        elif previous and not creator:
            original = json.dumps(sorted(previous))
    else:
        link = guardians.authorize_guardian(parent_id, student_id, set(), link_only=True)
        previous = set()
    if record:
        db.execute(
            "DELETE FROM school_grant_sync WHERE relationship_id=?", (record["relationship_id"],)
        )
    if (
        "manage_external_processing" not in permissions
        or not record
        or record["relationship_id"] != link["id"]
    ):
        db.execute(
            "DELETE FROM school_consents WHERE parent_id=? AND student_id=?",
            (parent_id, student_id),
        )
    db.execute(
        """INSERT INTO school_links(parent_id,student_id,relationship_id,permissions,original_permissions)
                  VALUES(?,?,?,?,?) ON CONFLICT(parent_id,student_id) DO UPDATE SET
                  relationship_id=excluded.relationship_id,permissions=excluded.permissions,
                  original_permissions=excluded.original_permissions""",
        (parent_id, student_id, link["id"], json.dumps(sorted(permissions)), original),
    )
    intended = upstream | set(json.loads(original or "[]"))
    if previous != intended:
        db.execute(
            "INSERT INTO school_grant_sync VALUES(?,?,?)",
            (link["id"], json.dumps(sorted(previous)), json.dumps(sorted(intended))),
        )


def unlink(db: Connection, actor: str, parent_id: str, student_id: str) -> None:
    row = db.execute(
        "SELECT * FROM school_links WHERE parent_id=? AND student_id=?", (parent_id, student_id)
    ).fetchone()
    if not row:
        return
    relation = guardians.relationship_by_id(row["relationship_id"])
    if (
        relation
        and not relation["revoked_at"]
        and relation["guardian_user_id"] == parent_id
        and relation["learner_user_id"] == student_id
    ):
        current = set(relation["permissions"])
        original = set(json.loads(row["original_permissions"] or "[]"))
        additions = set(json.loads(row["permissions"]))
        pending = db.execute(
            "SELECT previous FROM school_grant_sync WHERE relationship_id=?",
            (row["relationship_id"],),
        ).fetchone()
        if pending:
            additions.update(json.loads(pending["previous"]))
        keep = current - (additions - original)
        if row["original_permissions"] is None and not keep:
            guardians.revoke_guardian(row["relationship_id"], revoked_by=actor)
        else:
            guardians.update_guardian_permissions(row["relationship_id"], keep, expected=current)
    db.execute(
        "DELETE FROM school_consents WHERE parent_id=? AND student_id=?", (parent_id, student_id)
    )
    db.execute(
        "DELETE FROM school_links WHERE parent_id=? AND student_id=?", (parent_id, student_id)
    )
    audit(db, actor, student_id, "unlink:" + parent_id)


def change_link(actor: str, parent_id: str, student_id: str, permissions: set[str]) -> SchoolLink:
    if not permissions <= PERMISSIONS:
        raise SchoolError("INVALID_PERMISSION", 422)
    try:
        with transaction() as db:
            if permissions:
                require_authority(db, parent_id)
                require_student(db, student_id)
                _link(db, parent_id, student_id, permissions)
                audit(db, actor, student_id, "permissions:" + parent_id)
            else:
                unlink(db, actor, parent_id, student_id)
        if permissions:
            with transaction() as db:
                _active_child(db, parent_id, student_id)
    except ValueError:
        raise SchoolError("LINK_CONFLICT", 409) from None
    except OSError:
        raise SchoolError("SCHOOL_STORAGE_UNAVAILABLE", 503) from None
    return SchoolLink(parent_id=parent_id, student_id=student_id, permissions=sorted(permissions))


def create_student(parent_id: str, request_id: str, username: str, password: str) -> SchoolChild:
    # First commit the opaque ID reservation. A retry may only resume that identity.
    with transaction() as db:
        require_authority(db, parent_id)
        prior = db.execute(
            "SELECT * FROM school_provisioning WHERE parent_id=? AND request_id=?",
            (parent_id, request_id),
        ).fetchone()
        if not prior:
            # A reload loses the browser's idempotency key. Only the same
            # parent can finish their exact unactivated identity reservation.
            prior = db.execute(
                "SELECT * FROM school_provisioning WHERE parent_id=? AND username=? AND completed=0",
                (parent_id, username),
            ).fetchone()
        if prior:
            if prior["username"] != username:
                raise SchoolError("REQUEST_CONFLICT", 409)
            student_id = prior["student_id"]
            if prior["completed"]:
                return _active_child(db, parent_id, student_id)
        else:
            if identity.get_user(username) is not None:
                raise SchoolError("ACCOUNT_CONFLICT", 409)
            student_id = identity.new_user_id()
            db.execute(
                "INSERT INTO school_provisioning(parent_id,request_id,student_id,username) VALUES(?,?,?,?)",
                (parent_id, request_id, student_id, username),
            )

    password_hash = hash_password(password)
    try:
        with transaction() as db:
            require_authority(db, parent_id)
            reservation = db.execute(
                "SELECT completed FROM school_provisioning WHERE student_id=?", (student_id,)
            ).fetchone()
            if not reservation:
                raise SchoolError("REQUEST_CONFLICT", 409)
            if reservation["completed"]:
                return _active_child(db, parent_id, student_id)
            user = identity.get_user(username)
            if user is None:
                user = identity.save_user(
                    username, _PENDING, preset="learner", reserved_id=student_id
                )
            if user["id"] != student_id:
                raise SchoolError("ACCOUNT_CONFLICT", 409)
            if user["hash"] != _PENDING and not verify_password(password, user["hash"]):
                raise SchoolError("ACCOUNT_CONFLICT", 409)
            account(student_id, "learner")
            if not grants.grant_path(student_id).exists():
                grants.save_grant(student_id, grants.learner_grant(student_id))
            db.execute(
                "UPDATE school_provisioning SET completed=1 WHERE student_id=?", (student_id,)
            )
            require_student(db, student_id)
            _link(db, parent_id, student_id, set(_CREATOR), creator=True)
            if user["hash"] == _PENDING and not identity.set_password(
                username, password_hash, expected_user_id=student_id, expected_hash=_PENDING
            ):
                raise SchoolError("ACCOUNT_CONFLICT", 409)
            audit(db, parent_id, student_id, "create_learner")
        with transaction() as db:
            return _active_child(db, parent_id, student_id)
    except ValueError:
        raise SchoolError("ACCOUNT_CONFLICT", 409) from None
    except OSError:
        raise SchoolError("CREATION_INTERRUPTED", 503) from None
