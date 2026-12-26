"""Guard each operation at the current guardian link before exposing any material."""

import hashlib
import sqlite3
from typing import BinaryIO

from deeptutor.school_learning import security
from deeptutor.school_learning.contracts.textbooks import (
    SchoolBatchItem,
    SchoolBook,
    SchoolBookInput,
    SchoolBookReview,
    SchoolImport,
    SchoolPage,
    SchoolPageContent,
    SchoolPageEdit,
)
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.ingestion.documents import uncertain_fraction
from deeptutor.school_learning.storage import database
from deeptutor.school_learning.storage import textbooks as store
from deeptutor.utils.document_validator import DocumentValidator

MAX_UPLOAD_BYTES = DocumentValidator.MAX_FILE_SIZE


def create(db: sqlite3.Connection, parent: str, payload: SchoolBookInput) -> SchoolBook:
    security.require_parent(db, parent, payload.student_id, "assign_materials")
    book = store.create_book(db, payload)
    security.audit(db, parent, payload.student_id, "book_created")
    return book


def list_books(
    db: sqlite3.Connection,
    parent: str,
    student_id: str,
    grade: int | None = None,
    subject: str | None = None,
) -> list[SchoolBook]:
    security.require_parent(db, parent, student_id, "assign_materials")
    return store.list_books(db, student_id, grade, subject)


def require_book(db: sqlite3.Connection, parent: str, book_id: str) -> SchoolBook:
    book = store.get_book(db, book_id)
    try:
        security.require_parent(db, parent, book.student_id, "assign_materials")
    except SchoolError as exc:
        raise SchoolError("RESOURCE_NOT_FOUND", 404) from exc
    return book


def _kind(header: bytes) -> str:
    if header.startswith(b"%PDF-"):
        return "pdf"
    if header.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")) or (
        header.startswith(b"RIFF") and header[8:12] == b"WEBP"
    ):
        return "image"
    raise SchoolError("INVALID_SOURCE", 422)


def upload(parent: str, book_id: str, item: SchoolBatchItem, stream: BinaryIO) -> SchoolImport:
    with database.transaction() as db:
        book = require_book(db, parent, book_id)
    # Stream outside the write transaction, then recheck the link before publication.
    import_id = database.new_id()
    path = store.asset(store.material_dir(book.student_id), import_id)
    saved = created = False
    digest = hashlib.sha256()
    written = 0
    kind = ""
    try:
        with path.open("xb") as file:
            created = True
            path.chmod(0o600)
            while chunk := stream.read(1024 * 1024):
                if not written:
                    kind = _kind(chunk)
                written += len(chunk)
                if written > MAX_UPLOAD_BYTES:
                    raise SchoolError("SOURCE_TOO_LARGE", 413)
                file.write(chunk)
                digest.update(chunk)
        if not written:
            raise SchoolError("INVALID_SOURCE", 422)
        with database.transaction() as db:
            require_book(db, parent, book_id)
            submitted = store.insert_job(
                db, parent, book_id, item, kind, digest.hexdigest(), import_id
            )
            if submitted.import_id == import_id:
                security.audit(db, parent, book.student_id, "import_accepted")
        saved = submitted.import_id == import_id
        return submitted
    except OSError as error:
        raise SchoolError("SCHOOL_STORAGE_UNAVAILABLE", 503) from error
    finally:
        if created and not saved:
            path.unlink(missing_ok=True)


def status(db: sqlite3.Connection, parent: str, import_id: str) -> SchoolImport:
    job = store.get_job(db, import_id)
    require_book(db, parent, job["book_id"])
    return SchoolImport.model_validate(dict(job))


def cancel(db: sqlite3.Connection, parent: str, import_id: str) -> SchoolImport:
    status(db, parent, import_id)
    store.cancel_job(db, import_id)
    return status(db, parent, import_id)


def review(db: sqlite3.Connection, parent: str, book_id: str) -> SchoolBookReview:
    return store.book_review(db, require_book(db, parent, book_id))


def source(db: sqlite3.Connection, parent: str, page_id: str, revision: int) -> bytes:
    row = store.get_page(db, page_id)
    book = require_book(db, parent, row["book_id"])
    return store.read_image(db, book.student_id, page_id, revision)


def verified(db: sqlite3.Connection, parent: str, book_id: str) -> list[SchoolPage]:
    require_book(db, parent, book_id)
    return store.pages(db, book_id, approved_only=True)


def expected(
    db: sqlite3.Connection, parent: str, book_id: str, printed: list[int]
) -> SchoolBookReview:
    book = require_book(db, parent, book_id)
    store.set_expected(db, book_id, printed)
    return store.book_review(db, book)


def _current(db: sqlite3.Connection, parent: str, page_id: str, revision: int) -> SchoolPage:
    row = store.get_page(db, page_id)
    require_book(db, parent, row["book_id"])
    if row["revision"] != revision:
        raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
    current = next(
        (page for page in store.pages(db, row["book_id"]) if page.page_id == page_id), None
    )
    if not current:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    return current


def first_pass(db: sqlite3.Connection, parent: str, page_id: str) -> SchoolPageContent:
    row = store.get_page(db, page_id)
    require_book(db, parent, row["book_id"])
    return SchoolPageContent.model_validate_json(row["first_pass"])


def edit(db: sqlite3.Connection, parent: str, page_id: str, change: SchoolPageEdit) -> SchoolPage:
    _current(db, parent, page_id, change.revision)
    store.update_page(db, page_id, change.revision, change.content)
    security.audit(db, parent, store.get_page(db, page_id)["student_id"], "page_corrected")
    return _current(db, parent, page_id, change.revision + 1)


def discard(db: sqlite3.Connection, parent: str, page_id: str, revision: int) -> None:
    page = _current(db, parent, page_id, revision)
    if page.verified:
        raise SchoolError("SUBMISSION_CONFLICT", 409)
    security.audit(db, parent, store.get_page(db, page_id)["student_id"], "page_discarded")
    store.update_page(db, page_id, revision, page.content, discarded=True)


def valid_for_learning(content: SchoolPageContent) -> bool:
    if (
        content.printed is None
        or content.issues
        or uncertain_fraction(content.exercises + "\n" + content.visuals)
    ):
        return False
    for index, region in enumerate(content.regions):
        if not region.text or uncertain_fraction(region.text) or "�" in region.text:
            return False
        x1, y1, x2, y2 = region.box
        # A section scope cannot safely crop overlapping or ambiguous regions.
        for other in content.regions[:index]:
            a, b, c, d = other.box
            if max(x1, a) < min(x2, c) and max(y1, b) < min(y2, d):
                return False
    return True


def verify(db: sqlite3.Connection, parent: str, page_id: str, revision: int) -> SchoolPage:
    page = _current(db, parent, page_id, revision)
    if page.conflicts or not valid_for_learning(page.content):
        raise SchoolError("INVALID_PAGE_SELECTION", 422)
    # Verify the original still exists and matches the stored integrity record.
    source(db, parent, page_id, revision)
    if page.verified:
        return page
    store.update_page(db, page_id, revision, page.content, verified=True)
    security.audit(db, parent, store.get_page(db, page_id)["student_id"], "page_verified")
    return _current(db, parent, page_id, revision + 1)


def reconcile(db: sqlite3.Connection, parent: str, import_id: str) -> SchoolImport:
    from deeptutor.school_learning.storage import imports as leases

    status(db, parent, import_id)
    if not leases.reconcile(db, import_id):
        raise SchoolError("SUBMISSION_CONFLICT", 409)
    return status(db, parent, import_id)
