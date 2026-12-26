"""Reconcile private textbook files in an isolated offline copy."""

from contextlib import closing
from datetime import timedelta
from io import BytesIO
import os
import sqlite3

from cryptography.fernet import Fernet
import pytest

from deeptutor.multi_user import paths
from deeptutor.school_learning.application import textbook_service as books
from deeptutor.school_learning.contracts.textbooks import SchoolBatchItem
from deeptutor.school_learning.jobs import imports
from deeptutor.school_learning.recovery import RecoveryError, backup, capture, restore
from deeptutor.school_learning.security import privacy
from deeptutor.school_learning.storage import database, textbooks
from deeptutor.school_learning.storage import imports as leases
from tests.school_learning.assignment_fixtures import material, two_sections


def _upload(family, book, number):
    return books.upload(
        family.ids["alex"],
        book.book.book_id,
        SchoolBatchItem(batch_id="additional", item_id=f"photo{number}", position=number - 44),
        two_sections(number),
    )


def test_restore_removes_only_unreferenced_generated_files(family, tmp_path, monkeypatch):
    book = material(family, monkeypatch, end=43, pending=43)
    child = family.ids["emma"]
    working = _upload(family, book, 44)
    assert imports.claim(working.import_id)
    pending = _upload(family, book, 45)
    folder = textbooks.material_dir(child)
    with database.transaction(write=False) as db:
        protected = textbooks.protected_keys(db, child)
    assert {working.import_id, pending.import_id} <= protected
    keep = {folder / key for key in protected}
    abandoned = folder / ("a" * 32)
    abandoned.write_bytes(b"old interrupted render")
    old = (database.now() - timedelta(days=120)).timestamp()
    os.utime(abandoned, (old, old))
    recent = folder / ("b" * 32)
    recent.write_bytes(b"recent uncommitted render")
    stage = folder / "render-q8ab_923"
    stage.mkdir()
    fragment = stage / ("c" * 32)
    fragment.write_bytes(b"unfinished page")
    for marker in (stage / "unknown", folder / "operator-note"):
        marker.write_bytes(b"not generated")
        keep.add(marker)

    data = paths.SYSTEM_ROOT.parent
    key = Fernet.generate_key()
    snapshot, policy, target = tmp_path / "snapshot", tmp_path / "policy", tmp_path / "copy"
    backup(data, snapshot, key, [])
    with database.transaction() as db:
        privacy.cleanup(db, child)
    assert not abandoned.exists()
    assert recent.is_file() and fragment.is_file()
    receipt = capture(data, policy, key)
    restore(snapshot, target, key, policy, receipt)

    restored = target / "data"
    assert recent.is_file() and fragment.is_file()
    for item in (abandoned, recent, fragment):
        assert not (restored / item.relative_to(data)).exists()
    for item in keep:
        assert (restored / item.relative_to(data)).read_bytes() == item.read_bytes()
    with closing(
        sqlite3.connect(restored / "system/school-learning/school_learning.sqlite3")
    ) as db:
        assert textbooks.protected_keys(db, child) == protected


@pytest.mark.parametrize("kind", ["verified", "pending", "queued", "interrupted", "invalid_key"])
def test_damage_before_backup_blocks_textbook_release(family, tmp_path, monkeypatch, kind):
    book = material(family, monkeypatch, end=43, pending=43)
    child = family.ids["emma"]
    folder = textbooks.material_dir(child)
    if kind in {"queued", "interrupted"}:
        item = _upload(family, book, 44).import_id
        if kind == "interrupted":
            lease = imports.claim(item)
            assert lease
            with database.transaction() as db:
                assert leases.renew(db, item, lease.token, dispatch=True)
    else:
        with database.transaction() as db:
            item = db.execute(
                "SELECT image_key FROM school_pages WHERE verified=?", (kind != "pending",)
            ).fetchone()[0]
            if kind == "invalid_key":
                db.execute(
                    "UPDATE school_pages SET image_key='../invalid' WHERE image_key=?", (item,)
                )
    if kind == "queued":
        (folder / item).rename(tmp_path / "missing")
    elif kind != "invalid_key":
        (folder / item).write_bytes(b"synthetic damaged material")

    data = paths.SYSTEM_ROOT.parent
    key = Fernet.generate_key()
    snapshot, policy, target = tmp_path / "snapshot", tmp_path / "policy", tmp_path / "copy"
    backup(data, snapshot, key, [])
    receipt = capture(data, policy, key)
    with pytest.raises(RecoveryError) as denied:
        restore(snapshot, target, key, policy, receipt)
    assert (target / "data/system/school-learning/quarantine").is_file()
    assert child not in str(denied.value) and item not in str(denied.value)


def test_restore_needs_only_retained_page_images_and_resumable_uploads(
    family, tmp_path, monkeypatch
):
    book = material(family, monkeypatch, end=43, pending=43)
    child = family.ids["emma"]
    folder = textbooks.material_dir(child)
    cancelled = _upload(family, book, 44).import_id
    expired = _upload(family, book, 45).import_id
    # The upload endpoint accepts the PDF signature. Decoding still belongs
    # to the isolated import worker, never the recovery command.
    pending = books.upload(
        family.ids["alex"],
        book.book.book_id,
        SchoolBatchItem(batch_id="additional", item_id="pdf", position=2),
        BytesIO(b"%PDF-1.6 malformed test input"),
    )
    monkeypatch.setattr(
        imports, "run_in_isolated_process_sync", lambda *a, **k: pytest.fail("unexpected render")
    )
    with database.transaction() as db:
        books.cancel(db, family.ids["alex"], cancelled)
        retained, optional = db.execute(
            "SELECT image_key,import_id FROM school_pages WHERE verified"
        ).fetchone()
        stale = db.execute("SELECT image_key FROM school_pages WHERE NOT verified").fetchone()[0]
        before = (database.now() - timedelta(days=120)).isoformat()
        db.execute("UPDATE school_pages SET updated_at=? WHERE NOT verified", (before,))
        db.execute("UPDATE school_imports SET created_at=? WHERE import_id=?", (before, expired))
    for name in (optional, stale, cancelled, expired):
        (folder / name).rename(tmp_path / name)

    data = paths.SYSTEM_ROOT.parent
    key = Fernet.generate_key()
    snapshot, policy, target = tmp_path / "snapshot", tmp_path / "policy", tmp_path / "copy"
    backup(data, snapshot, key, [])
    receipt = capture(data, policy, key)
    restore(snapshot, target, key, policy, receipt)
    restored = target / "data"
    assert (restored / folder.relative_to(data) / retained).read_bytes() == (
        folder / retained
    ).read_bytes()
    with closing(
        sqlite3.connect(restored / "system/school-learning/school_learning.sqlite3")
    ) as db:
        assert db.execute("SELECT image_key FROM school_pages").fetchall() == [(retained,)]
        assert db.execute(
            "SELECT status,local_only FROM school_imports WHERE import_id=?", (pending.import_id,)
        ).fetchone() == ("queued", 1)
