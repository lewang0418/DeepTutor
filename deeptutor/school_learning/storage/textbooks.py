"""Persistence for the private shelf and current source revisions."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sqlite3

from deeptutor.school_learning.contracts.textbooks import (
    SchoolBatchItem,
    SchoolBook,
    SchoolBookInput,
    SchoolBookReview,
    SchoolImport,
    SchoolPage,
    SchoolPageContent,
    SchoolPageIssue,
)
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.ingestion.documents import RenderedPage
from deeptutor.school_learning.security import privacy
from deeptutor.school_learning.storage import database

_BOOKS = """
    SELECT b.book_id, b.student_id, b.title, b.edition, b.grade, b.subject,
           count(p.page_id) AS page_count, coalesce(sum(p.verified),0) AS verified_count
    FROM school_books b LEFT JOIN school_pages p ON p.book_id=b.book_id AND NOT p.discarded
      AND (p.verified OR p.updated_at>?)
"""


def _book_cutoff(db: sqlite3.Connection, book_id: str) -> str:
    row = db.execute("SELECT student_id FROM school_books WHERE book_id=?", (book_id,)).fetchone()
    if not row:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    return privacy.cutoff(db, row[0]).isoformat()


def create_book(db: sqlite3.Connection, payload: SchoolBookInput) -> SchoolBook:
    book = SchoolBook(
        **payload.model_dump(), book_id=database.new_id(), verified_count=0, page_count=0
    )
    db.execute(
        """INSERT INTO school_books(book_id, student_id, title, edition, grade, subject, created_at)
           VALUES(:book_id,:student_id,:title,:edition,:grade,:subject,:created_at)""",
        {**book.model_dump(), "created_at": database.now().isoformat()},
    )
    return book


def list_books(
    db: sqlite3.Connection, student_id: str, grade: int | None, subject: str | None
) -> list[SchoolBook]:
    rows = db.execute(
        _BOOKS
        + """ WHERE b.student_id=? AND (? IS NULL OR b.grade=?)
                     AND (? IS NULL OR b.subject=?) GROUP BY b.book_id ORDER BY b.created_at""",
        (privacy.cutoff(db, student_id).isoformat(), student_id, grade, grade, subject, subject),
    )
    return [SchoolBook(**dict(row)) for row in rows]


def get_book(db: sqlite3.Connection, book_id: str) -> SchoolBook:
    row = db.execute(
        _BOOKS + " WHERE b.book_id=? GROUP BY b.book_id", (_book_cutoff(db, book_id), book_id)
    ).fetchone()
    if not row:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    return SchoolBook(**dict(row))


def material_dir(student_id: str) -> Path:
    root = database.asset_dir(student_id) / "textbooks"
    if root.is_symlink():
        raise SchoolError("SCHOOL_STORAGE_UNAVAILABLE", 503)
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    return root


def asset(root: Path, key: str) -> Path:
    if not re.fullmatch(r"[a-f0-9]{32}", key) or (root / key).is_symlink():
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    return root / key


def read_image(db: sqlite3.Connection, student_id: str, page_id: str, revision: int) -> bytes:
    row = db.execute(
        """SELECT p.image_key,p.checksum FROM school_pages p
           JOIN school_books b USING(book_id)
           WHERE b.student_id=? AND p.page_id=? AND p.revision=? AND NOT p.discarded
             AND (p.verified OR p.updated_at>?)""",
        (student_id, page_id, revision, privacy.cutoff(db, student_id).isoformat()),
    ).fetchone()
    if not row:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    try:
        data = asset(material_dir(student_id), row["image_key"]).read_bytes()
    except OSError as exc:
        raise SchoolError("RESOURCE_NOT_FOUND", 404) from exc
    if hashlib.sha256(data).hexdigest() != row["checksum"]:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    return data


def get_job(db: sqlite3.Connection, import_id: str) -> sqlite3.Row:
    row = db.execute(
        """SELECT i.*,b.student_id FROM school_imports i JOIN school_books b USING(book_id)
           WHERE i.import_id=?""",
        (import_id,),
    ).fetchone()
    if not row or row["created_at"] <= privacy.cutoff(db, row["student_id"]).isoformat():
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    if row["replace_id"] and row["status"] in {"queued", "working", "retry"}:
        # The target can expire or change while a retake is queued or rendering.
        target = get_page(db, row["replace_id"])
        if target["book_id"] != row["book_id"] or target["revision"] != row["replace_revision"]:
            raise SchoolError("RESOURCE_NOT_FOUND", 404)
    return row


def insert_job(
    db: sqlite3.Connection,
    parent: str,
    book_id: str,
    item: SchoolBatchItem,
    file_type: str,
    checksum: str,
    import_id: str,
) -> SchoolImport:
    existing = db.execute(
        """SELECT * FROM school_imports WHERE book_id=? AND batch_id=?
           AND (item_id=? OR position=?)""",
        (book_id, item.batch_id, item.item_id, item.position),
    ).fetchone()
    if existing:
        existing = get_job(db, existing["import_id"])
        if (
            existing["checksum"] != checksum
            or existing["parent_id"] != parent
            or any(existing[k] != v for k, v in item.model_dump().items())
        ):
            raise SchoolError("SUBMISSION_CONFLICT", 409)
        return SchoolImport.model_validate(dict(existing))
    if item.replace_id is not None:
        page = get_page(db, item.replace_id)
        if page["book_id"] != book_id or page["revision"] != item.replace_revision:
            raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
    order = db.execute(
        """SELECT coalesce(max(CASE WHEN batch_id=? THEN batch_order END),
                  coalesce(max(batch_order),0)+1) FROM school_imports WHERE book_id=?""",
        (item.batch_id, book_id),
    ).fetchone()[0]
    db.execute(
        """INSERT INTO school_imports(import_id,book_id,parent_id,batch_id,item_id,position,batch_order,
            file_type,checksum,replace_id,replace_revision,status,created_at)
           VALUES(?,?,?,?,?,?,?,?,?,?,?,'queued',?)""",
        (
            import_id,
            book_id,
            parent,
            item.batch_id,
            item.item_id,
            item.position,
            order,
            file_type,
            checksum,
            item.replace_id,
            item.replace_revision,
            database.now().isoformat(),
        ),
    )
    return SchoolImport.model_validate(dict(get_job(db, import_id)))


def get_page(db: sqlite3.Connection, page_id: str) -> sqlite3.Row:
    row = db.execute(
        """SELECT p.*,b.student_id,i.file_type FROM school_pages p JOIN school_books b USING(book_id)
           JOIN school_imports i USING(import_id) WHERE page_id=? AND NOT discarded""",
        (page_id,),
    ).fetchone()
    if not row or (
        not row["verified"]
        and row["updated_at"] <= privacy.cutoff(db, row["student_id"]).isoformat()
    ):
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    return row


def pages(
    db: sqlite3.Connection,
    book_id: str,
    *,
    approved_only: bool = False,
    allowed_ids: set[str] | None = None,
) -> list[SchoolPage]:
    ids = json.dumps(sorted(allowed_ids)) if allowed_ids is not None else None
    rows = db.execute(
        """SELECT p.*,i.file_type FROM school_pages p JOIN school_imports i USING(import_id)
           WHERE p.book_id=? AND NOT discarded AND (verified OR (?=0 AND updated_at>?))
           AND (? IS NULL OR p.page_id IN (SELECT value FROM json_each(?)))
           ORDER BY p.batch_order,p.position,p.locator""",
        (book_id, approved_only, _book_cutoff(db, book_id), ids, ids),
    ).fetchall()
    contents = [SchoolPageContent.model_validate_json(row["content"]) for row in rows]
    images = Counter(row["checksum"] for row in rows)
    refs = Counter(page.printed for page in contents if page.printed)
    output = []
    for row, content in zip(rows, contents, strict=True):
        conflicts = []
        if not row["verified"]:
            if images[row["checksum"]] > 1:
                conflicts.append(SchoolPageIssue(code="duplicate_image", box=(0, 0, 1000, 1000)))
            if content.printed and refs[content.printed] > 1:
                conflicts.append(SchoolPageIssue(code="duplicate_number", box=(0, 850, 1000, 1000)))
        output.append(
            SchoolPage(
                page_id=row["page_id"],
                book_id=book_id,
                revision=row["revision"],
                locator=row["locator"],
                file_type=row["file_type"],
                verified=bool(row["verified"]),
                content=content,
                conflicts=conflicts,
            )
        )
    return output


def save_render(db: sqlite3.Connection, job: sqlite3.Row, page: RenderedPage) -> None:
    content = page.content.model_dump_json()
    if job["replace_id"] is not None:
        db.execute(
            """INSERT INTO school_superseded_images(student_id,image_key,replaced_at)
               SELECT ?,image_key,? FROM school_pages WHERE page_id=? AND revision=? AND book_id=?""",
            (
                job["student_id"],
                database.now().isoformat(),
                job["replace_id"],
                job["replace_revision"],
                job["book_id"],
            ),
        )
        # A retake changes the current image, never its position or first trial.
        updated = db.execute(
            """UPDATE school_pages SET import_id=?, locator=?, checksum=?, image_key=?, revision=revision+1,
               content=?,verified=0,updated_at=?
               WHERE book_id=? AND page_id=? AND revision=? AND NOT discarded""",
            (
                job["import_id"],
                page.locator,
                page.checksum,
                page.image_key,
                content,
                database.now().isoformat(),
                job["book_id"],
                job["replace_id"],
                job["replace_revision"],
            ),
        )
        if updated.rowcount != 1:
            raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
        return
    db.execute(
        """INSERT INTO school_pages(page_id,book_id,import_id,locator,batch_order,position,checksum,
           image_key,revision,first_pass,content,updated_at) VALUES(?,?,?,?,?,?,?,?,1,?,?,?)""",
        (
            database.new_id(),
            job["book_id"],
            job["import_id"],
            page.locator,
            job["batch_order"],
            job["position"],
            page.checksum,
            page.image_key,
            content,
            content,
            database.now().isoformat(),
        ),
    )


def book_review(db: sqlite3.Connection, book: SchoolBook) -> SchoolBookReview:
    rows = db.execute(
        """SELECT * FROM school_imports WHERE book_id=? AND created_at>?
             ORDER BY batch_order,position""",
        (book.book_id, privacy.cutoff(db, book.student_id).isoformat()),
    )
    jobs = [SchoolImport.model_validate(dict(row)) for row in rows]
    expected = json.loads(
        db.execute("SELECT expected FROM school_books WHERE book_id=?", (book.book_id,)).fetchone()[
            0
        ]
    )
    contents = pages(db, book.book_id)
    missing = sorted(set(expected) - {item.content.printed for item in contents})
    return SchoolBookReview(
        book=book, pages=contents, imports=jobs, expected=expected, missing=missing
    )


def cancel_job(db: sqlite3.Connection, import_id: str) -> None:
    if (
        db.execute(
            """UPDATE school_imports SET status='cancelled',owner=NULL,lease_until=NULL
           WHERE import_id=? AND status IN ('queued','working','retry')""",
            (import_id,),
        ).rowcount
        != 1
    ):
        raise SchoolError("SUBMISSION_CONFLICT", 409)


def set_expected(db: sqlite3.Connection, book_id: str, printed: list[int]) -> None:
    db.execute(
        "UPDATE school_books SET expected=? WHERE book_id=?",
        (json.dumps(sorted(set(printed))), book_id),
    )


def update_page(
    db: sqlite3.Connection,
    page_id: str,
    revision: int,
    content: SchoolPageContent,
    *,
    verified: bool = False,
    discarded: bool = False,
) -> None:
    current = get_page(db, page_id)
    changed = db.execute(
        """UPDATE school_pages SET content=?,revision=revision+1,verified=?,discarded=?,updated_at=?
           WHERE page_id=? AND revision=? AND NOT discarded AND (verified OR updated_at>?)""",
        (
            content.model_dump_json(),
            verified,
            discarded,
            database.now().isoformat(),
            page_id,
            revision,
            privacy.cutoff(db, current["student_id"]).isoformat(),
        ),
    )
    if changed.rowcount != 1:
        raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)


def expire(db: sqlite3.Connection, student_id: str, cutoff: str) -> set[str]:
    stale = db.execute(
        """SELECT p.image_key FROM school_pages p JOIN school_books b USING(book_id)
           WHERE b.student_id=? AND p.updated_at<=? AND NOT p.verified""",
        (student_id, cutoff),
    )
    expired = {row[0] for row in stale}
    expired.update(
        row[0]
        for row in db.execute(
            """DELETE FROM school_superseded_images WHERE student_id=? AND replaced_at<=? RETURNING image_key""",
            (student_id, cutoff),
        )
    )
    db.execute(
        """DELETE FROM school_pages WHERE updated_at<=? AND NOT verified
           AND book_id IN (SELECT book_id FROM school_books WHERE student_id=?)""",
        (cutoff, student_id),
    )
    jobs = db.execute(
        """DELETE FROM school_imports WHERE created_at<=?
           AND book_id IN (SELECT book_id FROM school_books WHERE student_id=?)
           AND NOT EXISTS (SELECT 1 FROM school_pages WHERE import_id=school_imports.import_id)
           RETURNING import_id""",
        (cutoff, student_id),
    )
    return expired.union(row[0] for row in jobs)


def protected_keys(db: sqlite3.Connection, student_id: str) -> set[str]:
    rows = db.execute(
        """SELECT import_id FROM school_imports JOIN school_books USING(book_id) WHERE student_id=?
           UNION SELECT image_key FROM school_pages JOIN school_books USING(book_id) WHERE student_id=?
           UNION SELECT image_key FROM school_superseded_images WHERE student_id=?""",
        (student_id, student_id, student_id),
    )
    return {row[0] for row in rows}
