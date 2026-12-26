"""Operational summaries count outcomes without collecting household details."""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import timedelta
import json
import sqlite3

import pytest

from deeptutor.school_learning import operations
from deeptutor.school_learning.operations import Event, Timing
from deeptutor.school_learning.storage import database


def test_timing_boundaries_failures_and_snapshot_isolation(monkeypatch, caplog):
    timings = operations.snapshot()["latency"]
    samples = [0, 10_000_000, 10_000_001, 1_000_000_000, 30_000_000_001]
    ticks = iter(tick for sample in samples for tick in (0, sample))
    monkeypatch.setattr(operations, "perf_counter_ns", lambda: next(ticks))
    for _ in samples[:-1]:
        with operations.timed(Timing.API):
            pass
    with pytest.raises(ValueError):
        with operations.timed(Timing.API):
            raise ValueError("private credentials")
    after = operations.snapshot()
    latency = after["latency"]
    difference = [
        new - old
        for new, old in zip(latency["counts"]["api"], timings["counts"]["api"], strict=True)
    ]
    assert sum(difference) == len(samples)
    assert latency["upper_ms"][-1] is None
    assert difference[0:2] == [2, 1]
    assert difference[latency["upper_ms"].index(1000)] == 1
    assert difference[-1] == 1
    assert "private credentials" not in json.dumps(after) + caplog.text
    latency["counts"]["api"].clear()
    after["counters"].clear()
    assert operations.snapshot()["latency"]["counts"]["api"]
    assert operations.snapshot()["counters"]


@pytest.mark.asyncio
async def test_timing_handles_cancellation_without_swallowing_it():
    before = sum(operations.snapshot()["latency"]["counts"]["provider"])
    with pytest.raises(asyncio.CancelledError):
        with operations.timed(Timing.PROVIDER):
            raise asyncio.CancelledError
    assert sum(operations.snapshot()["latency"]["counts"]["provider"]) == before + 1


def test_concurrent_updates_keep_exact_totals_with_fixed_space():
    def worker(_):
        for _ in range(100):
            operations.count(Event.DUPLICATE)
            with operations.timed(Timing.FEEDBACK):
                pass

    before = operations.snapshot()
    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(worker, range(16)))
    after = operations.snapshot()
    assert after["counters"]["duplicate"] - before["counters"]["duplicate"] == 1600
    assert set(after["counters"]) == {key.value for key in Event}
    assert set(after["latency"]["counts"]) == {key.value for key in Timing}
    counts = after["latency"]["counts"]["feedback"]
    assert len(counts) == len(before["latency"]["upper_ms"])
    assert sum(counts) - sum(before["latency"]["counts"]["feedback"]) == 1600


def test_closed_metrics_reject_arbitrary_labels_and_normal_snapshot_does_no_io(monkeypatch):
    def forbidden():
        pytest.fail("unexpected diagnostic probe")

    monkeypatch.setattr(database, "school_root", forbidden)
    before = operations.snapshot()
    with pytest.raises(TypeError) as counter:
        operations.count("private-pupil")
    with pytest.raises(TypeError) as timer:
        with operations.timed("private-pupil"):
            pass
    assert "private-pupil" not in str(counter.value) + str(timer.value)
    assert operations.snapshot() == before
    assert set(before) == {"counters", "latency"}


def test_diagnostics_are_aggregate_read_only_and_never_report_source_details(tmp_path, monkeypatch):
    root = tmp_path / "private-path"
    monkeypatch.setattr(database, "school_root", lambda: root)
    now = database.now()
    with database.transaction() as db:
        db.execute("INSERT INTO school_students(student_id) VALUES('private-child')")
        db.execute(
            """INSERT INTO school_books(book_id,student_id,title,edition,grade,subject,created_at)
                  VALUES('private-book','private-child','private-title','private-edition',4,'mathematics',?)""",
            (now.isoformat(),),
        )
        for index, state in enumerate(
            ("queued", "working", "working", "retry", "review", "failed", "cancelled", "reconcile")
        ):
            db.execute(
                """INSERT INTO school_imports (
                    import_id,book_id,parent_id,batch_id,item_id,position,batch_order,file_type,
                    checksum,status,lease_until,error,created_at)
                VALUES(?,'private-book','private-parent','private-batch',?,?,1,'pdf',
                    'private-checksum',?,?,'private-answer',?)""",
                (
                    f"private-{index}",
                    str(index),
                    index,
                    state,
                    (now + timedelta(days=1 if index == 2 else -1)).isoformat(),
                    now.isoformat(),
                ),
            )
        db.execute(
            "INSERT INTO school_deletions VALUES('private-account', ?,1)", (now.isoformat(),)
        )
    path = root / "school_learning.sqlite3"
    original = path.read_bytes()
    report = operations.snapshot(diagnostics=True)
    jobs = report["jobs"]
    assert jobs["pending_imports"] == 4 and jobs["expired_leases"] == 1
    assert jobs["imports"]["review"] == 1 and jobs["imports"]["working"] == 2
    assert jobs["imports"]["reconcile"] == 1 and jobs["imports"]["failed"] == 1
    assert jobs["running_help"] == 0 and jobs["pending_maintenance"] == 1
    assert report["disk"]["total_bytes"] >= report["disk"]["free_bytes"] >= 0
    assert "private-" not in json.dumps(report)
    assert path.read_bytes() == original
    assert list(root.iterdir()) == [path]


def test_absent_locked_and_quarantined_stores_never_become_empty_job_counts(tmp_path, monkeypatch):
    root = tmp_path / "private"
    monkeypatch.setattr(database, "school_root", lambda: root)
    assert operations.snapshot(diagnostics=True)["jobs"] is None
    assert not root.exists()
    with database.transaction():
        pass
    with closing(sqlite3.connect(root / "school_learning.sqlite3")) as db, db:
        db.execute("BEGIN EXCLUSIVE")
        assert operations.snapshot(diagnostics=True)["jobs"] is None
    (root / "quarantine").touch()
    report = operations.snapshot(diagnostics=True)
    assert report["jobs"] is None and report["disk"] is None


def test_unavailable_volume_and_uninitialised_schema_are_never_modified(
    tmp_path, monkeypatch, caplog
):
    def offline(path):
        raise PermissionError("private-path")

    monkeypatch.setattr(database, "school_root", lambda: tmp_path)
    monkeypatch.setattr(operations.shutil, "disk_usage", offline)
    store = tmp_path / "school_learning.sqlite3"
    store.touch()
    report = operations.snapshot(diagnostics=True)
    assert report["disk"] is None and report["jobs"] is None
    assert "private-path" not in json.dumps(report) + caplog.text
    assert store.stat().st_size == 0
