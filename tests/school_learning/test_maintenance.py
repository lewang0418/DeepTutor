"""One private storage problem must not stop another child's retention or other workers."""

import asyncio
from datetime import timedelta
import sqlite3

import pytest

from deeptutor.school_learning import maintenance
from deeptutor.school_learning.application import student_data
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.security import privacy
from deeptutor.school_learning.storage import database


@pytest.mark.parametrize("error", [PermissionError, SchoolError])
def test_one_failed_cleanup_rolls_back_without_blocking_a_sibling(
    family, monkeypatch, caplog, error
):
    with database.transaction() as db:
        first, second = [row[0] for row in db.execute("SELECT student_id FROM school_students")]
        for student in (first, second):
            assert privacy.record_event(db, student, "activity", "progress", "private answer")
    future = database.now() + timedelta(days=91)
    monkeypatch.setattr(database, "now", lambda: future)
    cleanup = privacy.cleanup

    def fail_after_cleanup(db, student):
        cleanup(db, student)
        if student == first:
            raise error("private answer")

    with monkeypatch.context() as patch:
        patch.setattr(privacy, "cleanup", fail_after_cleanup)
        student_data.maintain()
    with database.transaction(write=False) as db:
        assert [row[0] for row in db.execute("SELECT student_id FROM school_events")] == [first]
        assert not privacy.recent_events(db, first)
    assert "deferred" in caplog.text
    for private in (first, second, "private answer"):
        assert private not in caplog.text
    student_data.maintain()
    with database.transaction(write=False) as db:
        assert not db.execute("SELECT 1 FROM school_events").fetchone()


def test_interrupted_asset_removal_stays_blocked_until_retry(family, monkeypatch, caplog):
    student = family.ids["emma"]
    with database.transaction() as db:
        student_data.erase_records(db, student, database.now().isoformat())

    def unavailable(directory):
        raise PermissionError("private path")

    with monkeypatch.context() as patch:
        patch.setattr(student_data, "remove_assets", unavailable)
        student_data.maintain()
    with database.transaction(write=False) as db:
        assert student_data.status(db, student).pending
    assert "deferred" in caplog.text and "private path" not in caplog.text
    student_data.maintain()
    with database.transaction(write=False) as db:
        assert not student_data.status(db, student).pending


def test_database_failure_escapes_the_individual_retention_handler(family, monkeypatch):
    def unavailable(db, student):
        raise sqlite3.DatabaseError("transaction unavailable")

    monkeypatch.setattr(privacy, "cleanup", unavailable)
    with pytest.raises(sqlite3.DatabaseError):
        student_data.maintain()


@pytest.mark.asyncio
@pytest.mark.parametrize("failure", ["maintain", "reconcile_links", "recover"])
async def test_stages_run_independently_and_retry_on_next_pass(
    tmp_path, monkeypatch, caplog, failure
):
    monkeypatch.setattr(maintenance, "school_root", lambda: tmp_path)
    (tmp_path / "school_learning.sqlite3").touch()
    stages = ["maintain", "reconcile_links", "recover"]
    called = []

    def step(stage):
        called.append(stage)
        if stage == failure and called.count(stage) == 1:
            raise RuntimeError("private credentials")

    for stage in stages:
        monkeypatch.setattr(maintenance, stage, lambda stage=stage: step(stage))
    await maintenance._cycle()
    await maintenance._cycle()
    assert called == stages * 2
    assert "deferred" in caplog.text and "private credentials" not in caplog.text


@pytest.mark.asyncio
async def test_no_jobs_for_unused_or_quarantined_homes_and_shutdown_is_respected(
    tmp_path, monkeypatch
):
    root = tmp_path / "school"
    monkeypatch.setattr(maintenance, "school_root", lambda: root)
    called = []

    def cancel():
        called.append("cleanup")
        raise asyncio.CancelledError

    monkeypatch.setattr(maintenance, "maintain", cancel)
    monkeypatch.setattr(maintenance, "reconcile_links", lambda: called.append("links"))
    monkeypatch.setattr(maintenance, "recover", lambda: called.append("jobs"))
    await maintenance._cycle()
    assert not root.exists()
    root.mkdir()
    (root / "school_learning.sqlite3").touch()
    with pytest.raises(asyncio.CancelledError):
        await maintenance._cycle()
    (root / "quarantine").touch()
    await maintenance._cycle()
    assert called == ["cleanup"]
