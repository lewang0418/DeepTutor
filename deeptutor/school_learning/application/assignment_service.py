"""Private drafts, explicit preview, publication and safe scope reduction."""

from sqlite3 import Connection, Row

from deeptutor.school_learning import security
from deeptutor.school_learning.application import scoped_sources
from deeptutor.school_learning.application import textbook_service as books
from deeptutor.school_learning.application.scoped_sources import resolve_scope as resolve_scope
from deeptutor.school_learning.contracts.assignments import (
    AssignmentDetails,
    AssignmentIssue,
    AssignmentLibrary,
    AssignmentPlan,
    AssignmentReference,
    AssignmentScope,
    AssignmentSummary,
    ConfirmAssignment,
    EditAssignment,
    NewAssignment,
    ReviewAssignment,
)
from deeptutor.school_learning.domain import learning_time
from deeptutor.school_learning.domain.assignment_scope import (
    GOALS,
    Material,
    select_material,
    validate_plan,
)
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage import assignments as store


def _parent(db: Connection, actor: str, assignment_id: str) -> Row:
    row = store.load(db, assignment_id)
    try:
        security.require_parent(db, actor, row["student_id"], "assign_materials")
    except SchoolError as error:
        raise SchoolError("RESOURCE_NOT_FOUND", 404) from error
    return row


def _details(
    db: Connection, actor: str, row: Row, *, proposal: AssignmentPlan | None = None
) -> AssignmentDetails:
    student_id = row["student_id"]
    plan = proposal or AssignmentPlan.model_validate_json(row["plan"])
    book = books.require_book(db, actor, row["book_id"])
    if book.student_id != student_id:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    if row["status"] == "published" and not proposal:
        material = scoped_sources.frozen_material(db, row)
        if not scoped_sources.publisher_active(db, row):
            material.issues.append(AssignmentIssue(field="selection", code="access_changed"))
    else:
        material = _from_book(db, actor, row["book_id"], plan)
        previous = {(k.page_id, k.revision, k.index) for k in store.regions(row)}
        if proposal:
            if material.coordinates() == previous:
                material.issues.append(AssignmentIssue(field="selection", code="same_scope"))
            elif not material.coordinates() < previous:
                material.issues.append(AssignmentIssue(field="selection", code="wider_scope"))
        elif material.coordinates() != previous:
            material.issues.append(AssignmentIssue(field="selection", code="source_changed"))
    profile = security.settings(db, student_id)
    if row["status"] == "published":
        # A parent can still remove material after English is disabled.
        plan.english = plan.english and profile.english
    issues = validate_plan(plan, material, profile.english)
    return AssignmentDetails(
        assignment_id=row["assignment_id"],
        student_id=student_id,
        book_id=book.book_id,
        book_title=book.title,
        status=row["status"],
        plan=plan,
        references=material.references(),
        issues=issues,
        version=row["version"],
        scope_version=row["scope_version"],
        overdue=plan.deadline is not None and plan.deadline < learning_time.local_today(),
    )


def _from_book(db: Connection, actor: str, book_id: str, plan: AssignmentPlan) -> Material:
    review = books.review(db, actor, book_id)
    selected = select_material(review, plan.selection)
    scoped_sources.check_assets(db, review.book.student_id, selected)
    return selected


def library(db: Connection, actor: str, student_id: str) -> AssignmentLibrary:
    security.require_parent(db, actor, student_id, "assign_materials")
    child = security.child(db, actor, student_id)
    profile = security.settings(db, student_id)
    return AssignmentLibrary(
        daily_minutes=profile.daily_minutes
        if "manage_learning_time" in child.permissions
        else None,
        english=profile.english,
        goals=list(GOALS),
        assignments=[
            _details(db, actor, row)
            for row in store.collection(db, student_id, published_only=False)
        ],
    )


def details(db: Connection, actor: str, assignment_id: str) -> AssignmentDetails:
    return _details(db, actor, _parent(db, actor, assignment_id))


def create(db: Connection, actor: str, student_id: str, body: NewAssignment) -> AssignmentDetails:
    security.require_parent(db, actor, student_id, "assign_materials")
    book = books.require_book(db, actor, body.book_id)
    if book.student_id != student_id:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    if body.plan.policy:
        security.require_parent(db, actor, student_id, "manage_learning_time")
    row = store.replay(db, actor, student_id, body)
    if not row:
        selected = _from_book(db, actor, book.book_id, body.plan)
        row = store.insert(db, actor, student_id, body, selected.keys)
        security.audit(db, actor, student_id, "assignment_saved")
    return _details(db, actor, row)


def edit(db: Connection, actor: str, assignment_id: str, body: EditAssignment) -> AssignmentDetails:
    row = _parent(db, actor, assignment_id)
    if row["status"] != "draft" or row["version"] != body.version:
        raise SchoolError("SUBMISSION_CONFLICT", 409)
    previous = AssignmentPlan.model_validate_json(row["plan"])
    if previous.policy != body.plan.policy:
        security.require_parent(db, actor, row["student_id"], "manage_learning_time")
    selected = _from_book(db, actor, row["book_id"], body.plan)
    updated = store.update(db, row, body.plan, selected.keys)
    security.audit(db, actor, row["student_id"], "assignment_saved")
    return _details(db, actor, updated)


def preview(
    db: Connection, actor: str, assignment_id: str, body: ReviewAssignment
) -> AssignmentDetails:
    row = _parent(db, actor, assignment_id)
    if row["version"] != body.version or (row["status"] == "published") != (
        body.selection is not None
    ):
        raise SchoolError("SUBMISSION_CONFLICT", 409)
    plan = AssignmentPlan.model_validate_json(row["plan"])
    if body.selection is not None:
        plan.selection = body.selection
    details = _details(db, actor, row, proposal=plan if body.selection is not None else None)
    if not details.issues:
        material = _from_book(db, actor, row["book_id"], plan)
        details.preview_id = store.begin_review(db, row, actor, plan, material.keys)
    return details


def confirm(
    db: Connection, actor: str, assignment_id: str, body: ConfirmAssignment, *, narrow: bool
) -> AssignmentDetails:
    row = _parent(db, actor, assignment_id)
    if (
        row["last_confirmation"] == body.preview_id
        and row["publisher_id"] == actor
        and row["version"] == body.version + 1
        and (row["scope_version"] > 1) == narrow
    ):
        return _details(db, actor, row)
    if row["version"] != body.version or (row["status"] == "published") != narrow:
        raise SchoolError("SUBMISSION_CONFLICT", 409)
    reviewed = store.current_review(db, row, actor, body.preview_id)
    plan = AssignmentPlan.model_validate_json(reviewed["plan"])
    details = _details(db, actor, row, proposal=plan if narrow else None)
    material = _from_book(db, actor, row["book_id"], plan)
    if details.issues or material.issues or store.regions(reviewed) != material.keys:
        raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
    if narrow:
        learning_time.close_activity(db, row["student_id"], assignment_id)
    updated = store.publish(db, row, actor, reviewed, plan)
    security.audit(
        db, actor, row["student_id"], "assignment_narrowed" if narrow else "assignment_published"
    )
    return _details(db, actor, updated)


def assigned_scopes(db: Connection, student_id: str) -> list[AssignmentScope]:
    security.require_student(db, student_id)
    current = []
    for row in store.collection(db, student_id, published_only=True):
        try:
            current.append(resolve_scope(db, student_id, row["assignment_id"]))
        except SchoolError as exc:
            if exc.code not in {"ASSIGNMENT_SCOPE_CHANGED", "RESOURCE_NOT_FOUND"}:
                raise
    return sorted(current, key=lambda item: item.deadline)


def summary(db: Connection, scope: AssignmentScope) -> AssignmentSummary:
    refs: dict[str, AssignmentReference] = {}
    for source in scope.sources:
        if source.page_id not in refs:
            refs[source.page_id] = AssignmentReference(
                page_id=source.page_id,
                revision=source.revision,
                printed=source.printed,
                sections=[],
            )
        if source.section and source.section not in refs[source.page_id].sections:
            refs[source.page_id].sections.append(source.section)
    return AssignmentSummary(
        assignment_id=scope.assignment_id,
        book_title=scope.book_title,
        subject="mathematics",
        scope_version=scope.scope_version,
        deadline=scope.deadline,
        overdue=scope.deadline < learning_time.local_today(),
        english=scope.english,
        objectives=scope.objectives,
        references=list(refs.values()),
        balance=learning_time.balance(db, scope.student_id, scope.assignment_id),
    )
