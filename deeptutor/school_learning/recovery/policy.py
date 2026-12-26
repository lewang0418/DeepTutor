"""A separately stored, authenticated statement of current household authority."""

from contextlib import closing
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sqlite3

from cryptography.fernet import Fernet

from deeptutor.school_learning.application import preferences, student_data
from deeptutor.school_learning.contracts.family import CollectionPolicy
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.security import privacy
from deeptutor.school_learning.storage import database

from . import authority
from .archive import private_output
from .inventory import SCHOOL, STORE, check, readonly

GUARDIANS = Path("system/guardians.json")


def relationships(data: Path) -> list[dict]:
    file = data / GUARDIANS
    links = json.loads(file.read_text(encoding="utf-8")) if file.exists() else []
    check(isinstance(links, list) and len({row["id"] for row in links}) == len(links))
    return links


def identities(data: Path) -> dict[str, str]:
    file = data / "system/auth/users.json"
    if not file.exists():
        return {}
    accounts = json.loads(file.read_text(encoding="utf-8"))
    # Do not let a backup silently undo a change in credentials, account
    # class or eligibility. Only compare within the encrypted recovery index.
    states = {
        row["id"]: hashlib.sha256(
            json.dumps(
                [name, row["hash"], row.get("role"), row.get("disabled"), row.get("preset")]
            ).encode()
        ).hexdigest()
        for name, row in accounts.items()
    }
    check(len(states) == len(accounts))
    return states


def current(data: Path) -> dict:
    check(
        not (data / SCHOOL / "quarantine").exists(), "An unverified restore cannot issue a receipt"
    )
    result: dict = {
        "format": "school-policy-2",
        "host_controls": authority.host_controls(data),
        "limits": {},
        "access": [],
        "usage": {},
        "accounts": identities(data),
        "guardians": {
            r["id"]: [r["guardian_user_id"], r["learner_user_id"], r["permissions"]]
            for r in relationships(data)
            if not r["revoked_at"]
        },
        "parents": [],
        "links": {},
        "controls": {},
        "deletions": {},
        "instance": None,
    }
    if (data / STORE).exists():
        with closing(readonly(data / STORE)) as db:
            check(
                not db.execute("SELECT 1 FROM school_grant_sync").fetchone(),
                "Resolve interrupted grants before backup",
            )
            result["instance"] = db.execute(
                "SELECT instance_id FROM school_installation"
            ).fetchone()[0]
            result["parents"] = [
                r[0] for r in db.execute("SELECT parent_id FROM school_parents ORDER BY parent_id")
            ]
            result["links"] = {
                r["relationship_id"]: [
                    r["parent_id"],
                    r["student_id"],
                    json.loads(r["permissions"]),
                ]
                for r in db.execute("SELECT * FROM school_links")
            }
            result["controls"] = {
                row[0]: privacy.controls(db, row[0]).model_dump()
                for row in db.execute("SELECT student_id FROM school_students")
            }
            result["deletions"] = {
                r["student_id"]: r["deleted_at"]
                for r in db.execute("SELECT * FROM school_deletions")
            }
            result["limits"] = {uid: privacy.limits(db, uid) for uid in result["controls"]}
            result["access"] = authority.access(db)
            result["usage"] = authority.usage(db)
    return result


def capture(data: Path, path: Path, key: bytes) -> str:
    check(
        not path.resolve().is_relative_to(data.resolve()),
        "Keep recovery history outside the runtime data",
    )
    state = current(data)
    state["at"] = database.now().isoformat()
    raw = Fernet(key).encrypt(json.dumps(state).encode())
    with private_output(path) as output:
        output.write(raw)
    return hashlib.sha256(raw).hexdigest()


def verified(path: Path, receipt: str | None, cipher: Fernet, header: dict) -> dict:
    check(receipt and path.is_file(), "A current independently retained receipt is required")
    raw = path.read_bytes()
    check(hashlib.sha256(raw).hexdigest() == receipt, "Receipt does not match the current index")
    state = json.loads(cipher.decrypt(raw))
    check(state["format"] == "school-policy-2", "Capture a fresh policy using this recovery build")
    check(
        datetime.fromisoformat(header["at"])
        <= datetime.fromisoformat(state["at"])
        <= database.now(),
        "Recovery index predates this backup or clock is inconsistent",
    )
    check(
        header["instance"] is None or state["instance"] == header["instance"],
        "Recovery index belongs to another installation",
    )
    return state


def reconcile_accounts(data: Path, state: dict) -> None:
    check(
        authority.host_controls(data) == state["host_controls"],
        "Host authentication or grants changed. Use a current household backup.",
    )
    check(
        identities(data).items() <= state["accounts"].items(),
        "Account changes require a current household backup",
    )
    links = relationships(data)
    changed = False
    for row in links:
        if row["revoked_at"]:
            continue
        allowed = state["guardians"].get(row["id"])
        if not allowed or allowed[:2] != [row["guardian_user_id"], row["learner_user_id"]]:
            row["revoked_at"] = state["at"]
            row["revocation_reason"] = "offline recovery"
            changed = True
        else:
            keep = sorted(set(row["permissions"]) & set(allowed[2]))
            if keep != row["permissions"]:
                row["permissions"] = keep
                changed = True
    if changed:
        (data / GUARDIANS).write_text(
            json.dumps(links, indent=2, ensure_ascii=False), encoding="utf-8"
        )


def reconcile_school(db: sqlite3.Connection, state: dict) -> None:
    # Never reactivate an external task from an old copy. Parents can opt in again.
    db.execute("DELETE FROM school_consents")
    for (parent,) in db.execute("SELECT parent_id FROM school_parents").fetchall():
        if parent not in state["parents"]:
            db.execute("DELETE FROM school_parents WHERE parent_id=?", (parent,))
    for row in db.execute("SELECT * FROM school_links").fetchall():
        uid = row["relationship_id"]
        link = state["links"].get(uid)
        guardian = state["guardians"].get(uid)
        if (
            not link
            or not guardian
            or link[:2] != [row["parent_id"], row["student_id"]]
            or guardian[:2] != link[:2]
        ):
            db.execute("DELETE FROM school_links WHERE relationship_id=?", (uid,))
            continue
        allowed = set(link[2]) & set(json.loads(row["permissions"]))
        db.execute(
            "UPDATE school_links SET permissions=? WHERE relationship_id=?",
            (json.dumps(sorted(allowed)), uid),
        )
    for (student,) in db.execute("SELECT student_id FROM school_students").fetchall():
        check(student in state["controls"], "Unknown retention policy")
        marker = state["deletions"].get(student)
        if marker and marker != student_data.status(db, student).previous:
            student_data.erase_records(db, student, marker)
        check(not student_data.finish(db, student).pending, "Files are still quarantined")
        policy = CollectionPolicy.model_validate(state["controls"][student])
        preferences.apply_controls(db, student, policy, history=state["limits"][student])
    authority.verify(db, state)


def upgrade_awards(db: sqlite3.Connection, state: dict) -> None:
    """Settle retained proofs before the first read, without live host lookups or feedback."""
    from deeptutor.school_learning.application import mastery, rewards, scoped_sources

    check(database.in_offline_copy(), "Award upgrade requires an isolated copy")
    # reconcile_school already removed stale links, erased data and expired facts.
    # Use the verified guardian receipt because live accounts belong to the source home.
    for (student,) in db.execute("SELECT DISTINCT student_id FROM school_evidence").fetchall():
        rows = db.execute(
            """SELECT a.*,l.permissions FROM school_assignments a
               JOIN school_links l ON l.relationship_id=a.relationship_id
                 AND l.parent_id=a.publisher_id AND l.student_id=a.student_id
               WHERE a.student_id=? AND a.status='published'
                 AND NOT EXISTS (SELECT 1 FROM school_grant_sync s
                                 WHERE s.relationship_id=l.relationship_id)""",
            (student,),
        )
        scopes = []
        for row in rows:
            guardian = state["guardians"].get(row["relationship_id"])
            if (
                not guardian
                or "assign_materials" not in guardian[2]
                or "assign_materials" not in json.loads(row["permissions"])
            ):
                continue
            try:
                scope, _ = scoped_sources.validated_material(db, row)
            except SchoolError as exc:
                if exc.code not in {"ASSIGNMENT_SCOPE_CHANGED", "RESOURCE_NOT_FOUND"}:
                    raise
                continue
            scopes.append(scope)
        for history in mastery.permitted_history(db, student, scopes).values():
            rewards.reconcile(db, history)
