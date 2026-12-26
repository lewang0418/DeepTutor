"""Assignment endpoints. The learner identity always comes from authentication."""

from fastapi import APIRouter, Depends, Query, Request, Response

from deeptutor.school_learning.application import assignment_service as assignments
from deeptutor.school_learning.application.scoped_sources import source_image
from deeptutor.school_learning.contracts.assignments import (
    Activity,
    AssignmentDetails,
    AssignmentLibrary,
    AssignmentSummary,
    ConfirmAssignment,
    EditAssignment,
    NewAssignment,
    ReviewAssignment,
    SchoolToday,
    ScopeVersion,
    TimeBalance,
)
from deeptutor.school_learning.domain import learning_time
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage.database import transaction

from .dependencies import SchoolRoute, learner_id, parent_id

router = APIRouter(route_class=SchoolRoute)


def _identity_only(request: Request, *, versioned: bool = False) -> None:
    allowed = {"dt_workspace", "scope_version"} if versioned else {"dt_workspace"}
    if set(request.query_params) - allowed:
        raise SchoolError("INVALID_INPUT", 400)


@router.get("/students/{student_id}/assignments")
def assignment_library(student_id: str, current: str = Depends(parent_id)) -> AssignmentLibrary:
    with transaction(write=False) as db:
        return assignments.library(db, current, student_id)


@router.post("/students/{student_id}/assignments")
def create_assignment(
    student_id: str, body: NewAssignment, current: str = Depends(parent_id)
) -> AssignmentDetails:
    with transaction() as db:
        return assignments.create(db, current, student_id, body)


@router.get("/assignments/{assignment_id}")
def parent_assignment(assignment_id: str, current: str = Depends(parent_id)) -> AssignmentDetails:
    with transaction(write=False) as db:
        return assignments.details(db, current, assignment_id)


@router.put("/assignments/{assignment_id}")
def save_assignment(
    assignment_id: str, body: EditAssignment, current: str = Depends(parent_id)
) -> AssignmentDetails:
    with transaction() as db:
        return assignments.edit(db, current, assignment_id, body)


@router.post("/assignments/{assignment_id}/preview")
def preview_assignment(
    assignment_id: str, body: ReviewAssignment, current: str = Depends(parent_id)
) -> AssignmentDetails:
    with transaction() as db:
        return assignments.preview(db, current, assignment_id, body)


@router.post("/assignments/{assignment_id}/publish")
def publish_assignment(
    assignment_id: str, body: ConfirmAssignment, current: str = Depends(parent_id)
) -> AssignmentDetails:
    with transaction() as db:
        return assignments.confirm(db, current, assignment_id, body, narrow=False)


@router.post("/assignments/{assignment_id}/narrow")
def narrow_assignment(
    assignment_id: str, body: ConfirmAssignment, current: str = Depends(parent_id)
) -> AssignmentDetails:
    with transaction() as db:
        return assignments.confirm(db, current, assignment_id, body, narrow=True)


@router.get("/me/today")
def school_today(request: Request, current: str = Depends(learner_id)) -> SchoolToday:
    _identity_only(request)
    with transaction(write=False) as db:
        return SchoolToday(
            assignments=[
                assignments.summary(db, scope) for scope in assignments.assigned_scopes(db, current)
            ]
        )


@router.get("/me/assignments/{assignment_id}")
def learner_assignment(
    request: Request, assignment_id: str, current: str = Depends(learner_id)
) -> AssignmentSummary:
    _identity_only(request)
    with transaction(write=False) as db:
        return assignments.summary(db, assignments.resolve_scope(db, current, assignment_id))


@router.get(
    "/assignments/{assignment_id}/pages/{page_id}/source",
    response_class=Response,
    responses={200: {"content": {"image/png": {}, "text/plain": {"schema": {"type": "string"}}}}},
)
def assigned_source(
    request: Request,
    assignment_id: str,
    page_id: str,
    scope_version: int = Query(gt=0),
    current: str = Depends(learner_id),
) -> Response:
    _identity_only(request, versioned=True)
    with transaction(write=False) as db:
        if request.headers.get("accept", "").strip().lower() == "text/plain":
            # Use only the selected, verified regions. A page-level transcript
            # or diagram description may contain neighbouring sections.
            scope = assignments.resolve_scope(db, current, assignment_id, scope_version)
            selected = [source for source in scope.sources if source.page_id == page_id]
            if not selected:
                raise SchoolError("RESOURCE_NOT_FOUND", 404)
            return Response(
                content="\n\n".join(source.text for source in selected),
                media_type="text/plain",
                headers={"X-School-Printed": str(selected[0].printed), "Vary": "Accept"},
            )
        printed, data = source_image(db, current, assignment_id, scope_version, page_id)
    return Response(
        content=data,
        media_type="image/png",
        headers={"X-School-Printed": str(printed), "Vary": "Accept"},
    )


@router.get("/assignments/{assignment_id}/time")
def learning_balance(
    request: Request,
    assignment_id: str,
    scope_version: int = Query(gt=0),
    current: str = Depends(learner_id),
) -> TimeBalance:
    _identity_only(request, versioned=True)
    with transaction(write=False) as db:
        assignments.resolve_scope(db, current, assignment_id, scope_version)
        return learning_time.balance(db, current, assignment_id)


@router.post("/assignments/{assignment_id}/heartbeat")
def record_activity(
    assignment_id: str, body: Activity, current: str = Depends(learner_id)
) -> TimeBalance:
    with transaction() as db:
        assignments.resolve_scope(db, current, assignment_id, body.scope_version)
        return learning_time.heartbeat(db, current, assignment_id, body.device_id, body.active)


@router.post("/assignments/{assignment_id}/continue")
def continue_assignment(
    assignment_id: str, body: ScopeVersion, current: str = Depends(learner_id)
) -> TimeBalance:
    with transaction() as db:
        assignments.resolve_scope(db, current, assignment_id, body.scope_version)
        return learning_time.continue_practice(db, current, assignment_id)
