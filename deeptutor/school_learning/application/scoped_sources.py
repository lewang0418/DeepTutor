"""Re-authorize each protected delivery against the assignment's fixed page revisions."""

from functools import lru_cache
import hashlib
from io import BytesIO
from pathlib import Path
from sqlite3 import Connection, Row

from PIL import Image
from pydantic import ValidationError

from deeptutor.school_learning import security
from deeptutor.school_learning.application.textbook_service import valid_for_learning
from deeptutor.school_learning.contracts.assignments import (
    AssignmentIssue,
    AssignmentPlan,
    AssignmentScope,
    AssignmentSelection,
    ScopedSource,
)
from deeptutor.school_learning.contracts.textbooks import SchoolBookReview
from deeptutor.school_learning.domain.assignment_scope import (
    Material,
    select_material,
    validate_plan,
)
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage import assignments as store
from deeptutor.school_learning.storage import database
from deeptutor.school_learning.storage import textbooks as books


@lru_cache(maxsize=256)
def _matches(path: Path, checksum: str, stamp: tuple[int, ...]) -> bool:
    """Cache only the digest comparison for an unchanged private asset."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest() == checksum


def check_assets(db: Connection, student_id: str, material: Material) -> None:
    root = database.asset_dir(student_id) / "textbooks"
    for key in {key.page_id for key in material.keys}:
        if not valid_for_learning(material.pages[key].content):
            material.issues.append(
                AssignmentIssue(
                    field="selection",
                    code="source_changed",
                    printed=material.pages[key].content.printed,
                )
            )
    for ref in material.references():
        try:
            row = books.get_page(db, ref.page_id)
            path = books.asset(root, row["image_key"])
            stat = path.stat()
            stamp = (stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)
            if (
                not root.is_symlink()
                and row["student_id"] == student_id
                and row["verified"]
                and row["revision"] == ref.revision
                and _matches(path, row["checksum"], stamp)
            ):
                continue
        except (OSError, SchoolError):
            pass
        material.issues.append(
            AssignmentIssue(field="selection", code="source_changed", printed=ref.printed)
        )


def publisher_active(db: Connection, row: Row) -> bool:
    try:
        security.require_parent(db, row["publisher_id"], row["student_id"], "assign_materials")
        return (
            store.relationship(db, row["publisher_id"], row["student_id"]) == row["relationship_id"]
        )
    except SchoolError:
        return False


def frozen_material(db: Connection, row: Row) -> Material:
    # Never re-expand a whole-book or chapter selector when later pages arrive.
    keys = store.regions(row)
    book = books.get_book(db, row["book_id"])
    if book.student_id != row["student_id"]:
        raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
    review = SchoolBookReview(
        book=book,
        pages=books.pages(
            db, book.book_id, approved_only=True, allowed_ids={key.page_id for key in keys}
        ),
        imports=[],
        expected=[],
        missing=[],
    )
    # A whole-book expansion can exceed the explicit selector length limit.
    # storage.assignments.regions already validated the individual coordinates.
    allowed = select_material(review, AssignmentSelection.model_construct(regions=keys))
    check_assets(db, book.student_id, allowed)
    return allowed


def _resolve(
    db: Connection, student_id: str, assignment_id: str, scope_version: int | None
) -> tuple[AssignmentScope, Material]:
    security.require_student(db, student_id)
    row = store.load(db, assignment_id)
    if row["student_id"] != student_id or row["status"] != "published":
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    if (
        scope_version is not None and row["scope_version"] != scope_version
    ) or not publisher_active(db, row):
        raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
    return validated_material(db, row)


def validated_material(db: Connection, row: Row) -> tuple[AssignmentScope, Material]:
    """Validate an authorised assignment against its frozen source revisions."""
    assignment_id = row["assignment_id"]
    student_id = row["student_id"]
    try:
        material = frozen_material(db, row)
        plan = AssignmentPlan.model_validate_json(row["plan"])
        objectives = store.objectives(db, assignment_id)
    except ValidationError:
        raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409) from None
    if (
        not plan.deadline
        or validate_plan(plan, material, True)
        or {(obj.concept, obj.goal, obj.target, obj.recall_days) for obj in objectives}
        != {(g.concept, g.goal, plan.target, plan.recall_days) for g in plan.goals}
    ):
        raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
    sources = []
    for key in material.keys:
        page = material.pages[key.page_id]
        region = page.content.regions[key.index]
        if not page.content.printed or not region.text:
            raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
        # Whole-page exercise/diagram descriptions can contain other sections.
        sources.append(
            ScopedSource(
                page_id=key.page_id,
                revision=key.revision,
                printed=page.content.printed,
                section=region.section,
                text=region.text,
                objective_ids=[
                    obj.objective_id for obj in objectives if obj.concept in region.concepts
                ],
            )
        )
    return AssignmentScope(
        student_id=student_id,
        assignment_id=assignment_id,
        scope_version=row["scope_version"],
        book_id=row["book_id"],
        book_title=books.get_book(db, row["book_id"]).title,
        deadline=plan.deadline,
        english=plan.english and security.settings(db, student_id).english,
        objectives=objectives,
        sources=sources,
    ), material


def resolve_scope(
    db: Connection, student_id: str, assignment_id: str, scope_version: int | None = None
) -> AssignmentScope:
    return _resolve(db, student_id, assignment_id, scope_version)[0]


def source_image(
    db: Connection, student_id: str, assignment_id: str, scope_version: int, page_id: str
) -> tuple[int, bytes]:
    _, material = _resolve(db, student_id, assignment_id, scope_version)
    selected = [key for key in material.keys if key.page_id == page_id]
    if not selected:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    page = material.pages[page_id]
    if not page.content.printed:
        raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
    original = books.read_image(db, student_id, page_id, page.revision)
    # Round edges inwards. A disconnected selection leaves white gaps, never a
    # rectangle that reveals the excluded text between two permitted regions.
    with Image.open(BytesIO(original), formats=("PNG",)) as image:
        width, height = image.size
        allowed = Image.new("RGB", image.size, "white")
        boxes = []
        for key in selected:
            x, y, right, bottom = page.content.regions[key.index].box
            box = (
                (x * width + 999) // 1000,
                (y * height + 999) // 1000,
                right * width // 1000,
                bottom * height // 1000,
            )
            if box[0] >= box[2] or box[1] >= box[3]:
                raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
            allowed.paste(image.crop(box), box)
            boxes.append(box)
        extent = (
            min(b[0] for b in boxes),
            min(b[1] for b in boxes),
            max(b[2] for b in boxes),
            max(b[3] for b in boxes),
        )
        output = BytesIO()
        allowed.crop(extent).save(output, format="PNG")
    return page.content.printed, output.getvalue()
