"""Private guardian textbook management. No general-purpose file routes."""

from io import BytesIO

from fastapi import APIRouter, BackgroundTasks, Depends, Form, Query, Response, UploadFile
from PIL import Image
from pydantic import ValidationError

from deeptutor.school_learning.application import textbook_service as books
from deeptutor.school_learning.contracts.textbooks import (
    SchoolBatchItem,
    SchoolBook,
    SchoolBookInput,
    SchoolBookReview,
    SchoolExpectedPages,
    SchoolImport,
    SchoolPage,
    SchoolPageContent,
    SchoolPageEdit,
    SchoolPageRevision,
)
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.jobs.imports import run_import
from deeptutor.school_learning.storage.database import transaction

from .dependencies import SchoolRoute, parent_id

router = APIRouter(route_class=SchoolRoute)


def _schedule(tasks: BackgroundTasks, job: SchoolImport) -> None:
    if job.status in {"queued", "working", "retry"}:
        tasks.add_task(run_import, job.import_id)


@router.get("/textbooks")
def shelf(
    student_id: str,
    grade: int | None = None,
    subject: str | None = None,
    current: str = Depends(parent_id),
) -> list[SchoolBook]:
    with transaction() as db:
        return books.list_books(db, current, student_id, grade, subject)


@router.post("/textbooks")
def create_book(payload: SchoolBookInput, current: str = Depends(parent_id)) -> SchoolBook:
    with transaction() as db:
        return books.create(db, current, payload)


@router.post("/textbooks/{book_id}/imports", status_code=202)
def upload_page(
    book_id: str,
    file: UploadFile,
    tasks: BackgroundTasks,
    batch_id: str = Form(),
    item_id: str = Form(),
    position: int = Form(),
    replace_id: str | None = Form(default=None),
    replace_revision: int | None = Form(default=None),
    current: str = Depends(parent_id),
) -> SchoolImport:
    try:
        item = SchoolBatchItem(
            batch_id=batch_id,
            item_id=item_id,
            position=position,
            replace_id=replace_id,
            replace_revision=replace_revision,
        )
    except ValidationError:
        raise SchoolError("INVALID_INPUT", 422) from None
    job = books.upload(current, book_id, item, file.file)
    _schedule(tasks, job)
    return job


@router.get("/imports/{import_id}")
def import_status(
    import_id: str, tasks: BackgroundTasks, current: str = Depends(parent_id)
) -> SchoolImport:
    with transaction() as db:
        job = books.status(db, current, import_id)
    _schedule(tasks, job)
    return job


@router.post("/imports/{import_id}/cancel")
def cancel_import(import_id: str, current: str = Depends(parent_id)) -> SchoolImport:
    with transaction() as db:
        return books.cancel(db, current, import_id)


@router.post("/imports/{import_id}/reconcile")
def reconcile_import(
    import_id: str, tasks: BackgroundTasks, current: str = Depends(parent_id)
) -> SchoolImport:
    with transaction() as db:
        job = books.reconcile(db, current, import_id)
    _schedule(tasks, job)
    return job


@router.get("/textbooks/{book_id}/pages")
def review_book(
    book_id: str, tasks: BackgroundTasks, current: str = Depends(parent_id)
) -> SchoolBookReview:
    with transaction() as db:
        review = books.review(db, current, book_id)
    for job in review.imports:
        _schedule(tasks, job)
    return review


@router.put("/textbooks/{book_id}/expected")
def set_expected_pages(
    book_id: str, expected: SchoolExpectedPages, current: str = Depends(parent_id)
) -> SchoolBookReview:
    with transaction() as db:
        return books.expected(db, current, book_id, expected.printed)


@router.get("/textbooks/{book_id}/verified")
def eligible_pages(book_id: str, current: str = Depends(parent_id)) -> list[SchoolPage]:
    with transaction() as db:
        return books.verified(db, current, book_id)


@router.get("/pages/{page_id}/first-pass")
def first_extraction(page_id: str, current: str = Depends(parent_id)) -> SchoolPageContent:
    with transaction() as db:
        return books.first_pass(db, current, page_id)


@router.get(
    "/pages/{page_id}/source",
    response_class=Response,
    responses={200: {"content": {"image/png": {}}}},
)
def review_source(
    page_id: str,
    revision: int = Query(gt=0),
    thumbnail: bool = False,
    current: str = Depends(parent_id),
) -> Response:
    with transaction() as db:
        data = books.source(db, current, page_id, revision)
    if thumbnail:
        with Image.open(BytesIO(data)) as image:
            image.thumbnail((220, 280))
            output = BytesIO()
            image.save(output, format="PNG")
            data = output.getvalue()
    return Response(content=data, media_type="image/png")


@router.patch("/pages/{page_id}")
def edit_page(page_id: str, body: SchoolPageEdit, current: str = Depends(parent_id)) -> SchoolPage:
    with transaction() as db:
        return books.edit(db, current, page_id, body)


@router.post("/pages/{page_id}/verify")
def verify_page(
    page_id: str, body: SchoolPageRevision, current: str = Depends(parent_id)
) -> SchoolPage:
    with transaction() as db:
        return books.verify(db, current, page_id, body.revision)


@router.post("/pages/{page_id}/discard", status_code=204)
def discard_candidate(
    page_id: str, body: SchoolPageRevision, current: str = Depends(parent_id)
) -> Response:
    with transaction() as db:
        books.discard(db, current, page_id, body.revision)
    return Response(status_code=204)
