"""Household administration is separate from school-record access."""

from deeptutor.multi_user import identity
from deeptutor.school_learning.contracts.family import SchoolAccount
from deeptutor.school_learning.security import account, audit
from deeptutor.school_learning.storage.database import transaction

from .enrollment import unlink


def accounts() -> list[SchoolAccount]:
    with transaction(write=False) as db:
        parents = {row[0] for row in db.execute("SELECT parent_id FROM school_parents")}
        return [
            SchoolAccount(
                user_id=user["id"],
                name=user["username"],
                parent=user["id"] in parents,
                learner=user["preset"] == "learner",
            )
            for user in identity.list_user_info()
            if user["role"] == "user"
            and user["preset"] in {"standard", "learner"}
            and not user["disabled"]
        ]


def authority(actor: str, target: str, enabled: bool) -> None:
    with transaction() as db:
        if enabled:
            account(target, "standard")
            change = db.execute("INSERT OR IGNORE INTO school_parents VALUES(?)", (target,))
        else:
            for row in db.execute(
                "SELECT student_id FROM school_links WHERE parent_id=?", (target,)
            ).fetchall():
                unlink(db, actor, target, row["student_id"])
            change = db.execute("DELETE FROM school_parents WHERE parent_id=?", (target,))
        if change.rowcount:
            audit(db, actor, target, "grant_parent" if enabled else "revoke_parent")
