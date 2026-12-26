"""Revisions, shelf ownership and verification against private synthetic sources."""

from contextlib import contextmanager
from datetime import timedelta
from io import BytesIO
from pathlib import Path
import sqlite3

from PIL import Image
from pydantic import ValidationError
import pytest

from deeptutor.runtime.isolated_worker import run_in_isolated_process_sync
from deeptutor.school_learning import operations, security
from deeptutor.school_learning.application import textbook_service as books
from deeptutor.school_learning.contracts.textbooks import (
    SchoolBookInput,
    SchoolPageContent,
    SchoolPageEdit,
    SchoolRegion,
)
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.ingestion import documents, recognition
from deeptutor.school_learning.jobs import imports
from deeptutor.school_learning.security import providers
from deeptutor.school_learning.storage import database
from tests.school_learning.test_book_recognition import fixture_pdf, photograph


@pytest.fixture
def shelf(tmp_path, monkeypatch):
    conn = sqlite3.connect(tmp_path / "shelf.sqlite3")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    base = Path(database.__file__).parent / "migrations" / "001_family.sql"
    conn.executescript(base.read_text(encoding="utf-8"))
    conn.executemany("INSERT INTO school_students(student_id) VALUES(?)", [("emma",), ("ella",)])
    migration = Path(database.__file__).parent / "migrations" / "002_textbooks.sql"
    conn.executescript(migration.read_text(encoding="utf-8"))

    def require_parent(db, parent, student, permission):
        if parent != "alex" or student not in ("emma", "ella") or permission != "assign_materials":
            raise SchoolError("ACCESS_DENIED")

    monkeypatch.setattr(security, "require_parent", require_parent)
    monkeypatch.setattr(database, "asset_dir", lambda student_id: tmp_path / student_id)

    @contextmanager
    def transaction(**kwargs):
        with conn:
            yield conn

    def refuse(*args):
        raise SchoolError("ACCESS_DENIED")

    monkeypatch.setattr(database, "transaction", transaction)
    monkeypatch.setattr(providers, "authorized_config", refuse)
    monkeypatch.setattr(
        imports, "run_in_isolated_process_sync", lambda _, *args, **kwargs: documents.render(*args)
    )
    with conn:
        yield conn
    conn.close()


def new_book(db, student="emma"):
    payload = SchoolBookInput(
        title="Matematiikka 4", edition="syksy", grade=4, subject="mathematics", student_id=student
    )
    return books.create(db, "alex", payload)


def test_separate_shelves_and_durable_title(shelf):
    a = new_book(shelf)
    b = new_book(shelf, "ella")
    assert a.book_id != b.book_id and a.verified_count == 0
    assert a.title == b.title == "Matematiikka 4"
    shelf.commit()
    assert books.list_books(shelf, "alex", "emma") == [a]
    assert books.list_books(shelf, "alex", "ella", grade=4, subject="mathematics") == [b]
    assert books.list_books(shelf, "alex", "emma", grade=3) == []
    assert books.list_books(shelf, "alex", "emma", subject="music") == []
    with pytest.raises(SchoolError):
        books.list_books(shelf, "other", "emma")
    with pytest.raises(SchoolError):
        books.require_book(shelf, "other", a.book_id)
    for invalid in [{"title": " "}, {"grade": 3}, {"subject": ""}, {"subject": "music"}]:
        payload = {"title": a.title, "grade": 4, "student_id": "emma", "subject": "mathematics"}
        with pytest.raises(ValidationError):
            SchoolBookInput.model_validate(payload | invalid)
    with pytest.raises(ValidationError):
        SchoolBookInput.model_validate({"title": a.title, "grade": 4, "student_id": "emma"})
    assert len(books.list_books(shelf, "alex", "emma")) == 1


def capture(book, *, content=None, batch="batch1", item="item1", position=0, replace=None):
    options = books.SchoolBatchItem(
        batch_id=batch,
        item_id=item,
        position=position,
        replace_id=replace.page_id if replace else None,
        replace_revision=replace.revision if replace else None,
    )
    return books.upload("alex", book.book_id, options, BytesIO(content or photograph()))


def test_private_upload_validation_and_retry(shelf, monkeypatch):
    book = new_book(shelf)
    with pytest.raises(SchoolError):
        capture(book, content=b"not an image")
    with monkeypatch.context() as tiny:
        tiny.setattr(books, "MAX_UPLOAD_BYTES", 100)
        with pytest.raises(SchoolError):
            capture(book)
    assert books.review(shelf, "alex", book.book_id).imports == []
    accepted = capture(book)
    assert accepted.status == "queued"
    assert capture(book) == accepted
    with pytest.raises(SchoolError):
        capture(book, content=photograph("lightgreen"))
    with pytest.raises(SchoolError):
        books.status(shelf, "other", accepted.import_id)
    imports.run_import(accepted.import_id)
    data = books.review(shelf, "alex", book.book_id)
    assert data.imports[0].status == "review"
    assert not data.pages[0].verified and len(data.pages) == 1
    assert capture(book).import_id == accepted.import_id
    assert books.source(shelf, "alex", data.pages[0].page_id, 1).startswith(b"\x89PNG")
    with pytest.raises(SchoolError):
        books.source(shelf, "other", data.pages[0].page_id, 1)
    assert not books.verified(shelf, "alex", book.book_id)


def test_ordered_batch_retake_and_failed_addition(shelf):
    book = new_book(shelf)
    second = capture(book, item="two", position=1, content=photograph("lightgreen"))
    first = capture(book, item="one")
    imports.run_import(second.import_id)
    imports.run_import(first.import_id)
    pages = books.review(shelf, "alex", book.book_id).pages
    assert len(pages) == 2
    assert Image.open(BytesIO(books.source(shelf, "alex", pages[0].page_id, 1))).getpixel(
        (0, 0)
    ) == (255, 255, 255)
    replacement = capture(book, batch="new", replace=pages[0], content=photograph("lightblue"))
    imports.run_import(replacement.import_id)
    new = books.review(shelf, "alex", book.book_id).pages
    assert new[1] == pages[1] and new[0].revision == 2 and new[0].page_id == pages[0].page_id
    with pytest.raises(SchoolError):
        books.source(shelf, "alex", pages[0].page_id, 1)
    with pytest.raises(SchoolError):
        capture(book, batch="stale", replace=pages[0])
    broken = capture(book, batch="broken", content=b"%PDF-1.6\ninvalid")
    imports.run_import(broken.import_id)
    assert books.status(shelf, "alex", broken.import_id).status == "failed"
    assert books.review(shelf, "alex", book.book_id).pages == new


def test_real_pdf_reopens_all_locators(shelf, monkeypatch):
    book = new_book(shelf)
    job = capture(book, content=fixture_pdf())
    monkeypatch.setattr(imports, "run_in_isolated_process_sync", run_in_isolated_process_sync)
    imports.run_import(job.import_id)
    pages = books.review(shelf, "alex", book.book_id).pages
    assert [page.locator for page in pages] == [1, 2, 3, 4, 5, 6]
    assert pages[4].content.printed == 42
    assert 6 == len({page.page_id for page in pages})
    assert all(not page.verified for page in pages)
    assert not pages[-1].content.regions[0].text
    assert books.source(shelf, "alex", pages[-1].page_id, 1)


def test_expiring_lease_durable_status_and_cancellation(shelf, monkeypatch):
    clock = database.now()
    monkeypatch.setattr(database, "now", lambda: clock)
    job = capture(new_book(shelf))
    first = imports.claim(job.import_id)
    assert first and not imports.claim(job.import_id)
    clock += timedelta(hours=1)
    second = imports.claim(job.import_id)
    assert second and second.token != first.token
    assert not imports.renew(first) and imports.renew(second)
    books.cancel(shelf, "alex", job.import_id)
    assert not imports.claim(job.import_id)
    assert not imports.renew(second)
    assert books.status(shelf, "alex", job.import_id).status == "cancelled"


def test_transient_job_limited_and_rechecks_parent(shelf, monkeypatch):
    clock = database.now()
    monkeypatch.setattr(database, "now", lambda: clock)
    book = new_book(shelf)
    job = capture(book)
    calls = []

    def unavailable(*args, **kwargs):
        calls.append(True)
        raise TimeoutError

    monkeypatch.setattr(imports, "run_in_isolated_process_sync", unavailable)
    for _ in range(5):
        imports.run_import(job.import_id)
        imports.run_import(job.import_id)
        clock += timedelta(hours=1)
    status = books.status(shelf, "alex", job.import_id)
    assert status.status == "failed" and status.attempts == 3 and len(calls) == 3
    another = capture(book, batch="another")

    def denied(*args):
        raise SchoolError("ACCESS_DENIED")

    monkeypatch.setattr(security, "require_parent", denied)
    imports.run_import(another.import_id)
    assert len(calls) == 3
    with pytest.raises(SchoolError):
        books.review(shelf, "alex", book.book_id)


def test_external_recognition_minimised_and_not_retried_after_unknown_effect(shelf, monkeypatch):
    recorder = []
    approved = []

    def configured(db, learner, purpose):
        approved.append((learner, purpose))
        return object()

    async def vision(**kwargs):
        recorder.append(kwargs)
        if len(recorder) > 1:
            raise TimeoutError
        return candidate(42).model_dump_json()

    monkeypatch.setattr(providers, "authorized_config", configured)
    monkeypatch.setattr(recognition, "complete_with_config", vision)
    book = new_book(shelf)
    first = capture(book)
    imports.run_import(first.import_id)
    output = books.review(shelf, "alex", book.book_id).pages[0].content
    assert output.printed == 42 and output.chapter == "Murtoluvut"
    assert not output.regions[0].concepts
    assert approved == [("emma", "recognition")]
    assert len(recorder) == 1 and recorder[0]["max_retries"] == 0
    assert recorder[0]["image_data"] and recorder[0]["allow_image_fallback"] is False
    assert "emma" not in recorder[0]["prompt"] and book.title not in recorder[0]["prompt"]
    second = capture(book, batch="other", content=photograph("yellow"))
    before = operations.snapshot()["counters"]["import_failed"]
    imports.run_import(second.import_id)
    imports.run_import(second.import_id)
    assert books.status(shelf, "alex", second.import_id).status == "reconcile"
    assert operations.snapshot()["counters"]["import_failed"] == before + 1
    assert len(recorder) == 2
    assert len(books.review(shelf, "alex", book.book_id).pages) == 2


def candidate(printed):
    return SchoolPageContent(
        printed=printed,
        chapter="Murtoluvut",
        regions=[
            SchoolRegion(
                section="Vertailu",
                text="Kumpi on suurempi, 1/3 vai 1/4?",
                box=(0, 0, 1000, 1000),
                concepts=["unit_comparison"],
            )
        ],
        exercises="Tehtävä 1",
        visuals="",
        issues=[],
    )


def edit(shelf, page, content):
    return books.edit(
        shelf, "alex", page.page_id, SchoolPageEdit(revision=page.revision, content=content)
    )


def verify(shelf, page):
    return books.verify(shelf, "alex", page.page_id, page.revision)


def test_current_verified_revision_and_retake(shelf):
    book = new_book(shelf)
    imports.run_import(capture(book).import_id)
    original = books.review(shelf, "alex", book.book_id).pages[0]
    with pytest.raises(SchoolError):
        verify(shelf, original)
    edited = edit(shelf, original, candidate(42))
    assert not books.verified(shelf, "alex", book.book_id)
    confirmed = verify(shelf, edited)
    assert confirmed.verified and confirmed.revision == 3
    assert books.verified(shelf, "alex", book.book_id) == [confirmed]
    with pytest.raises(SchoolError) as err:
        verify(shelf, edited)
    assert err.value.status == 409
    with pytest.raises(SchoolError):
        books.verify(shelf, "other", confirmed.page_id, confirmed.revision)
    assert books.review(shelf, "alex", book.book_id).book.verified_count == 1
    assert books.first_pass(shelf, "alex", original.page_id).printed is None
    changed = edit(shelf, confirmed, candidate(43))
    assert changed.content.printed == 43 and not changed.verified
    assert not books.verified(shelf, "alex", book.book_id)
    with pytest.raises(SchoolError):
        books.source(shelf, "alex", confirmed.page_id, confirmed.revision)


def test_retake_cannot_replace_the_first_recognition_trial(shelf, monkeypatch):
    book = new_book(shelf)
    imports.run_import(capture(book).import_id)
    original = books.review(shelf, "alex", book.book_id).pages[0]
    first = books.first_pass(shelf, "alex", original.page_id)
    assert first.printed is None

    async def vision(**kwargs):
        return candidate(42).model_dump_json()

    monkeypatch.setattr(providers, "authorized_config", lambda *args: object())
    monkeypatch.setattr(recognition, "complete_with_config", vision)
    replacement = capture(book, batch="retake", replace=original, content=photograph("lightblue"))
    imports.run_import(replacement.import_id)
    current = books.review(shelf, "alex", book.book_id).pages[0]
    assert current.page_id == original.page_id
    assert current.content.printed == 42 and not current.verified
    assert books.first_pass(shelf, "alex", current.page_id) == first


def test_duplicates_conflicts_and_sparse_reference_checks(shelf):
    book = new_book(shelf)
    for i, photo in enumerate([photograph(), photograph(), photograph("lightgreen")]):
        imports.run_import(capture(book, item=str(i), position=i, content=photo).import_id)
    first, duplicate, other = books.review(shelf, "alex", book.book_id).pages
    assert {issue.code for issue in first.conflicts} == {"duplicate_image"}
    edited = edit(shelf, first, candidate(42))
    with pytest.raises(SchoolError):
        verify(shelf, edited)
    books.discard(shelf, "alex", duplicate.page_id, duplicate.revision)
    second = edit(shelf, other, candidate(42))
    assert {issue.code for issue in second.conflicts} == {"duplicate_number"}
    with pytest.raises(SchoolError):
        verify(shelf, second)
    revised = edit(shelf, second, candidate(44))
    assert verify(shelf, edited).verified and verify(shelf, revised).verified
    assert books.expected(shelf, "alex", book.book_id, [42, 43, 44]).missing == [43]
    assert not books.expected(shelf, "alex", book.book_id, [42, 44]).missing
    with pytest.raises(SchoolError):
        books.expected(shelf, "other", book.book_id, [42])


def test_invalid_regions_and_uncertain_denominators_block_approval(shelf):
    book = new_book(shelf)
    imports.run_import(capture(book).import_id)
    page = books.review(shelf, "alex", book.book_id).pages[0]
    content = candidate(42)
    content.regions[0].text = "Tehtävä 2. 1/? vai 1/2?"
    page = edit(shelf, page, content)
    with pytest.raises(SchoolError):
        verify(shelf, page)
    overlap = candidate(42)
    overlap.regions.append(overlap.regions[0])
    page = edit(shelf, page, overlap)
    with pytest.raises(SchoolError):
        verify(shelf, page)
    assert books.verified(shelf, "alex", book.book_id) == []


def test_retention_and_deletion_cascade(shelf):
    from deeptutor.school_learning.textbooks import retire

    book = new_book(shelf)
    imports.run_import(capture(book).import_id)
    imports.run_import(capture(book, batch="next", content=photograph("lightgreen")).import_id)
    a, b = books.review(shelf, "alex", book.book_id).pages
    verified = verify(shelf, edit(shelf, a, candidate(42)))
    other = new_book(shelf, "ella")
    imports.run_import(capture(other).import_id)
    assert len(list((database.asset_dir("emma") / "textbooks").iterdir())) == 4
    cutoff = database.now() + timedelta(days=1)
    retire(shelf, "emma", cutoff)
    retire(shelf, "emma", cutoff)
    assert len(list((database.asset_dir("emma") / "textbooks").iterdir())) == 2
    assert books.review(shelf, "alex", book.book_id).pages == [verified]
    assert len(books.review(shelf, "alex", other.book_id).pages) == 1
    shelf.execute("DELETE FROM school_students WHERE student_id='emma'")
    assert not shelf.execute(
        "SELECT 1 FROM school_pages WHERE book_id=?", (book.book_id,)
    ).fetchone()
    assert not shelf.execute("PRAGMA foreign_key_check").fetchall()


def test_reclaim_expired_dispatch_reconciles_locally_without_resending(shelf, monkeypatch):
    from deeptutor.school_learning.storage import imports as leases

    clock = database.now()
    monkeypatch.setattr(database, "now", lambda: clock)
    job = capture(new_book(shelf))
    first = imports.claim(job.import_id)
    assert leases.renew(shelf, job.import_id, first.token, dispatch=True)
    clock += timedelta(hours=1)
    before = operations.snapshot()["counters"]["import_failed"]
    assert not imports.claim(job.import_id)
    assert not imports.claim(job.import_id)
    assert operations.snapshot()["counters"]["import_failed"] == before + 1
    assert books.status(shelf, "alex", job.import_id).status == "reconcile"
    assert books.reconcile(shelf, "alex", job.import_id).status == "queued"
    monkeypatch.setattr(
        providers, "authorized_config", lambda *args: pytest.fail("Unexpected provider")
    )
    imports.run_import(job.import_id)
    assert books.status(shelf, "alex", job.import_id).status == "review"


def test_replaced_image_keys_cleaned(shelf):
    from deeptutor.school_learning.textbooks import retire

    book = new_book(shelf)
    imports.run_import(capture(book).import_id)
    page = books.review(shelf, "alex", book.book_id).pages[0]
    imports.run_import(
        capture(book, batch="next", content=photograph("lightgreen"), replace=page).import_id
    )
    current = books.review(shelf, "alex", book.book_id).pages[0]
    verify(shelf, edit(shelf, current, candidate(42)))
    retire(shelf, "emma", database.now() + timedelta(days=1))
    assert len(list((database.asset_dir("emma") / "textbooks").iterdir())) == 2


def test_idempotent_current_approval_and_audit_contains_no_source(shelf):
    book = new_book(shelf)
    imports.run_import(capture(book).import_id)
    page = books.review(shelf, "alex", book.book_id).pages[0]
    saved = verify(shelf, edit(shelf, page, candidate(42)))
    assert verify(shelf, saved) == saved
    log = [
        tuple(row) for row in shelf.execute("SELECT actor_id,target_id,action FROM school_audit")
    ]
    assert log == [
        ("alex", "emma", action)
        for action in ("book_created", "import_accepted", "page_corrected", "page_verified")
    ]


def test_asset_collision_does_not_remove_an_accepted_original(shelf, monkeypatch):
    book = new_book(shelf)
    job = capture(book)
    monkeypatch.setattr(database, "new_id", lambda: job.import_id)
    with pytest.raises(SchoolError):
        capture(book, batch="copy")
    assert (database.asset_dir("emma") / "textbooks" / job.import_id).read_bytes() == photograph()


def test_linked_material_directory_and_out_of_bounds_boxes_rejected(shelf, tmp_path):
    from deeptutor.school_learning.contracts.textbooks import SchoolPageIssue

    with pytest.raises(ValidationError):
        SchoolPageIssue(code="blur", box=(600, 10, 500, 40))
    book = new_book(shelf)
    directory = database.asset_dir("emma")
    directory.mkdir()
    (directory / "textbooks").symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(SchoolError):
        capture(book)


def test_damaged_image_fails_approval_and_authenticated_read(shelf):
    from deeptutor.school_learning.storage import textbooks as store

    book = new_book(shelf)
    imports.run_import(capture(book).import_id)
    page = books.review(shelf, "alex", book.book_id).pages[0]
    pending = edit(shelf, page, candidate(42))
    key = store.get_page(shelf, page.page_id)["image_key"]
    (store.material_dir("emma") / key).write_bytes(b"damaged")
    with pytest.raises(SchoolError):
        verify(shelf, pending)
    assert not books.verified(shelf, "alex", book.book_id)
    with pytest.raises(SchoolError):
        books.source(shelf, "alex", page.page_id, pending.revision)


def test_interrupted_staging_purged_after_cutoff(shelf):
    from deeptutor.school_learning.storage import textbooks as store
    from deeptutor.school_learning.textbooks import retire

    new_book(shelf)
    root = store.material_dir("emma")
    interrupted = root / database.new_id()
    interrupted.write_bytes(b"pending upload")
    stale = root / "render-abcdefgh"
    stale.mkdir()
    (stale / database.new_id()).write_bytes(b"partial output")
    retire(shelf, "emma", database.now() - timedelta(days=1))
    assert interrupted.exists() and stale.exists()
    retire(shelf, "emma", database.now() + timedelta(days=1))
    assert not interrupted.exists() and not stale.exists()


def test_migration_requires_verified_copy_and_restores_the_original(tmp_path, monkeypatch):
    # Exercise the exact migration prefix on a disposable v1 file, never host data.
    scripts = database.migrations()[:2]
    assert [version for version, _ in scripts] == [1, 2]
    monkeypatch.setattr(database, "migrations", lambda: scripts)
    original = sqlite3.connect(tmp_path / "original.sqlite3")
    scratch = sqlite3.connect(tmp_path / "copy.sqlite3")
    try:
        original.executescript(scripts[0][1])
        original.execute("PRAGMA user_version=1")
        original.execute("INSERT INTO school_students(student_id) VALUES('emma')")
        original.commit()
        original.backup(scratch)
        with pytest.raises(SchoolError) as err:
            database.migrate(scratch)
        assert err.value.code == "SCHOOL_UPGRADE_REQUIRED"
        database.migrate(scratch, verified_upgrade=True)
        assert scratch.execute("PRAGMA user_version").fetchone()[0] == 2
        assert scratch.execute("SELECT COUNT(*) FROM school_books").fetchone()[0] == 0
        assert scratch.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        original.backup(scratch)
        assert scratch.execute("PRAGMA user_version").fetchone()[0] == 1
        assert not scratch.execute(
            "SELECT 1 FROM sqlite_master WHERE name='school_books'"
        ).fetchone()
        assert scratch.execute("SELECT student_id FROM school_students").fetchone()[0] == "emma"
    finally:
        original.close()
        scratch.close()


def test_equivalent_page_and_photo_in_separate_books_keep_first_pass_data_separate(
    shelf, monkeypatch
):
    # Exercise the review mechanics with a deterministic provider double, not the
    # externally reviewed Finnish textbook accuracy benchmark.
    photo_book = new_book(shelf)
    pdf_book = new_book(shelf)
    monkeypatch.setattr(providers, "authorized_config", lambda *args: object())

    async def vision(**kwargs):
        return candidate(42).model_dump_json()

    monkeypatch.setattr(recognition, "complete_with_config", vision)
    imports.run_import(capture(photo_book).import_id)

    def refuse(*args):
        raise SchoolError("ACCESS_DENIED")

    monkeypatch.setattr(providers, "authorized_config", refuse)
    imports.run_import(capture(pdf_book, content=fixture_pdf()).import_id)
    image = books.review(shelf, "alex", photo_book.book_id).pages[0]
    pdf = books.review(shelf, "alex", pdf_book.book_id).pages[4]
    assert (image.locator, pdf.locator) == (1, 5)
    for page in [image, pdf]:
        first = books.first_pass(shelf, "alex", page.page_id)
        assert first.printed == 42 and first.regions[0].text
        checked = verify(shelf, edit(shelf, page, candidate(42)))
        assert checked.verified and checked.content.printed == 42
        assert books.first_pass(shelf, "alex", page.page_id) == first
        assert books.source(shelf, "alex", page.page_id, checked.revision).startswith(b"\x89PNG")
        assert books.verified(shelf, "alex", page.book_id) == [checked]


def test_expired_imports_and_unverified_pages_fail_closed_at_the_cutoff(shelf, monkeypatch):
    from deeptutor.school_learning.storage import textbooks as store
    from deeptutor.school_learning.textbooks import retire

    start = database.now()
    now = [start]
    monkeypatch.setattr(database, "now", lambda: now[0])
    shelf.execute(
        "UPDATE school_students SET controls=? WHERE student_id='emma'", ('{"retention_days":1}',)
    )
    book = new_book(shelf)
    draft = capture(book)
    imports.run_import(draft.import_id)
    page = books.review(shelf, "alex", book.book_id).pages[0]
    page = edit(shelf, page, candidate(42))
    chosen = capture(book, batch="verified", content=photograph("lightgreen"))
    imports.run_import(chosen.import_id)
    second = books.review(shelf, "alex", book.book_id).pages[1]
    approved = verify(shelf, edit(shelf, second, candidate(43)))
    waiting = capture(book, batch="pending", content=photograph("yellow"))
    sibling = new_book(shelf, "ella")
    imports.run_import(capture(sibling).import_id)
    now[0] += timedelta(days=1, microseconds=-1)
    assert books.source(shelf, "alex", page.page_id, page.revision)
    assert books.status(shelf, "alex", waiting.import_id).status == "queued"
    now[0] += timedelta(microseconds=1)
    review = books.review(shelf, "alex", book.book_id)
    assert review.pages == [approved] and not review.imports
    assert review.book.page_count == review.book.verified_count == 1
    assert books.list_books(shelf, "alex", "emma")[0] == review.book
    assert len(books.review(shelf, "alex", sibling.book_id).pages) == 1
    assert books.source(shelf, "alex", approved.page_id, approved.revision)
    for perform in (
        lambda: edit(shelf, page, candidate(44)),
        lambda: verify(shelf, page),
        lambda: books.discard(shelf, "alex", page.page_id, page.revision),
        lambda: books.first_pass(shelf, "alex", page.page_id),
        lambda: books.source(shelf, "alex", page.page_id, page.revision),
        lambda: store.read_image(shelf, "emma", page.page_id, page.revision),
        lambda: books.status(shelf, "alex", waiting.import_id),
        lambda: books.reconcile(shelf, "alex", waiting.import_id),
        lambda: capture(book),
        lambda: capture(book, batch="retake", replace=page),
    ):
        with pytest.raises(SchoolError) as error:
            perform()
        assert error.value.status == 404
    monkeypatch.setattr(imports, "_process", lambda *args: pytest.fail("Expired import ran"))
    imports.run_import(waiting.import_id)
    retire(shelf, "emma", start)
    assert not shelf.execute(
        "SELECT 1 FROM school_pages WHERE page_id=?", (page.page_id,)
    ).fetchone()
    assert not shelf.execute(
        "SELECT 1 FROM school_imports WHERE import_id=?", (waiting.import_id,)
    ).fetchone()
    assert books.review(shelf, "alex", book.book_id).pages == [approved]


def test_shortened_retention_blocks_queued_retake_of_expired_target(shelf, monkeypatch):
    from deeptutor.school_learning.security import privacy

    start = database.now()
    now = [start]
    monkeypatch.setattr(database, "now", lambda: now[0])
    book = new_book(shelf)
    imports.run_import(capture(book).import_id)
    old = books.review(shelf, "alex", book.book_id).pages[0]
    now[0] += timedelta(hours=1)
    job = capture(book, batch="retake", replace=old)
    monkeypatch.setattr(privacy, "limits", lambda db, student_id: {"expiry": start.isoformat()})
    monkeypatch.setattr(imports, "_process", lambda *args: pytest.fail("Expired retake ran"))
    imports.run_import(job.import_id)
    assert not books.review(shelf, "alex", book.book_id).pages
    with pytest.raises(SchoolError):
        books.first_pass(shelf, "alex", old.page_id)


def test_in_flight_render_cannot_publish_or_dispatch_after_expiry(shelf, monkeypatch):
    stamp = [database.now()]
    monkeypatch.setattr(database, "now", lambda: stamp[0])
    book = new_book(shelf)
    job = capture(book)

    def delayed_render(_, *args, **kwargs):
        rendered = documents.render(*args)
        stamp[0] += timedelta(days=90)
        return rendered

    monkeypatch.setattr(imports, "run_in_isolated_process_sync", delayed_render)
    monkeypatch.setattr(
        providers, "authorized_config", lambda *args: pytest.fail("Expired upload dispatch")
    )
    imports.run_import(job.import_id)
    assert books.review(shelf, "alex", book.book_id).pages == []
    assert not shelf.execute("SELECT 1 FROM school_pages").fetchone()
