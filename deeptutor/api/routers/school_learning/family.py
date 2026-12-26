"""School administrators grant authority. Guardians access individual children."""

import hashlib
import json
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import ConfigDict, field_validator

from deeptutor.api.routers.auth import RegisterRequest
from deeptutor.school_learning.application import enrollment, family
from deeptutor.school_learning.contracts.family import (
    SchoolAccount,
    SchoolAuthority,
    SchoolChild,
    SchoolLink,
    SchoolLinkChange,
    SchoolPortal,
)
from deeptutor.school_learning.operations import snapshot
from deeptutor.school_learning.security import child, children
from deeptutor.school_learning.storage.database import transaction
from deeptutor.services.auth import TokenPayload

from .dependencies import SchoolRoute, admin_id, parent_id, school_user

router = APIRouter(route_class=SchoolRoute)


@router.get("/admin/diagnostics")
def school_diagnostics(_: str = Depends(admin_id)) -> dict:
    """Process counters and read-only gauges, with no learner or request labels."""
    return snapshot(diagnostics=True)


@router.get("/admin/accounts")
def school_accounts(_: str = Depends(admin_id)) -> list[SchoolAccount]:
    return family.accounts()


@router.put("/admin/parents/{user_id}")
def school_authority(
    user_id: str, body: SchoolAuthority, actor: str = Depends(admin_id)
) -> SchoolAuthority:
    family.authority(actor, user_id, body.enabled)
    return body


@router.get("/students")
def school_students(actor: str = Depends(parent_id)) -> list[SchoolChild]:
    with transaction(write=False) as db:
        return children(db, actor)


@router.get("/me/access")
def adult_portal(current: TokenPayload = Depends(school_user)) -> SchoolPortal:
    if current.role == "admin":
        return SchoolPortal(user_id=current.user_id, portal="admin", revision="")
    with transaction(write=False) as db:
        if not db.execute(
            "SELECT 1 FROM school_parents WHERE parent_id=?", (current.user_id,)
        ).fetchone():
            return SchoolPortal(user_id=current.user_id, portal="unavailable", revision="")
        links = children(db, current.user_id)
        # Also invalidate open views on relinking, cleanup or deletion in another tab.
        membership = [
            (
                link.student_id,
                link.permissions,
                tuple(
                    db.execute(
                        """SELECT relationship_id,deleted_at,pending FROM school_links
                   LEFT JOIN school_deletions USING(student_id) WHERE student_id=? AND parent_id=?""",
                        (link.student_id, current.user_id),
                    ).fetchone()
                ),
            )
            for link in links
        ]
    return SchoolPortal(
        user_id=current.user_id,
        portal="parent",
        revision=hashlib.sha256(json.dumps(membership, sort_keys=True).encode()).hexdigest(),
    )


class NewSchoolChild(RegisterRequest):
    model_config = ConfigDict(extra="forbid")
    request_id: UUID

    @field_validator("password")
    @classmethod
    def limit_credential(cls, value: str) -> str:
        if len(value.encode()) > 72:
            raise ValueError("Password exceeds host limit")
        return value


@router.post("/students")
def add_school_child(body: NewSchoolChild, actor: str = Depends(parent_id)) -> SchoolChild:
    return enrollment.create_student(actor, str(body.request_id), body.username, body.password)


@router.get("/students/{student_id}")
def school_child(student_id: str, actor: str = Depends(parent_id)) -> SchoolChild:
    with transaction(write=False) as db:
        return child(db, actor, student_id)


@router.get("/admin/links")
def school_links(_: str = Depends(admin_id)) -> list[SchoolLink]:
    return enrollment.links()


@router.put("/admin/links/{parent}/{student}")
def school_change_link(
    parent: str, student: str, body: SchoolLinkChange, actor: str = Depends(admin_id)
) -> SchoolLink:
    return enrollment.change_link(actor, parent, student, set(body.permissions))
