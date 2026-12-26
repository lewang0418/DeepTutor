"""Process-local school diagnostics (OM01–11). No labels, request data or event history."""

from bisect import bisect_left
from collections.abc import Iterator
from contextlib import closing, contextmanager
from enum import Enum
from pathlib import Path
import shutil
import sqlite3
from threading import Lock
from time import perf_counter_ns
from typing import Any


class Timing(Enum):
    API = "api"
    FEEDBACK = "feedback"
    PROVIDER = "provider"
    DB_WAIT = "db_wait"


class Event(Enum):
    IMPORT_FAILED = "import_failed"
    DB_BUSY = "db_busy"
    ACCESS_DENIED = "access_denied"
    SAVE_FAILED = "save_failed"
    DUPLICATE = "duplicate"
    BACKUP_OK = "backup_ok"
    BACKUP_FAILED = "backup_failed"
    RESTORE_OK = "restore_ok"
    RESTORE_FAILED = "restore_failed"


_UPPER_MS = (10, 50, 100, 250, 500, 1000, 2000, 3000, 5000, 10000, 30000)
_UPPER_NS = tuple(ms * 1_000_000 for ms in _UPPER_MS)
_counts = dict.fromkeys(Event, 0)
_buckets = {metric: [0] * (len(_UPPER_MS) + 1) for metric in Timing}
_lock = Lock()


def count(event: Event) -> None:
    if not isinstance(event, Event):
        raise TypeError("Expected a school event")
    with _lock:
        _counts[event] += 1


@contextmanager
def timed(metric: Timing) -> Iterator[None]:
    """Measure a complete operation, including exceptions and cancellation."""
    if not isinstance(metric, Timing):
        raise TypeError("Expected a school timing")
    start = perf_counter_ns()
    try:
        yield
    finally:
        bucket = bisect_left(_UPPER_NS, perf_counter_ns() - start)
        with _lock:
            _buckets[metric][bucket] += 1


def _jobs(path: Path, now: str) -> dict[str, Any]:
    # The normal transaction helper could initialize a database. Diagnostics
    # only query an existing store and never wait behind a long-running writer.
    uri = path.resolve(strict=True).as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True, timeout=0.05)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        imports = dict.fromkeys(
            ("queued", "working", "retry", "review", "failed", "cancelled", "reconcile"), 0
        )
        for status, total in db.execute(
            "SELECT status,COUNT(*) FROM school_imports GROUP BY status"
        ):
            if status in imports:
                imports[status] = total
        leases, help_turns, maintenance = db.execute(
            """SELECT
               (SELECT COUNT(*) FROM school_imports
                WHERE status='working' AND (lease_until IS NULL OR lease_until<=?)),
               (SELECT COUNT(*) FROM school_help_turns WHERE status='running'),
               (SELECT COUNT(*) FROM school_grant_sync)
                 + (SELECT COUNT(*) FROM school_deletions WHERE pending=1)""",
            (now,),
        ).fetchone()
    return {
        "imports": imports,
        "pending_imports": sum(imports[key] for key in ("queued", "working", "retry")),
        "expired_leases": leases,
        "running_help": help_turns,
        "pending_maintenance": maintenance,
    }


def snapshot(*, diagnostics: bool = False) -> dict[str, Any]:
    """Copy the current counters and noncumulative millisecond histograms.

    Each bucket includes its upper bound. The last, unbounded bucket holds
    longer operations. The optional disk and job gauges are null if unavailable.
    """
    with _lock:
        result: dict[str, Any] = {
            "counters": {key.value: value for key, value in _counts.items()},
            "latency": {
                "upper_ms": [*_UPPER_MS, None],
                "counts": {key.value: list(values) for key, values in _buckets.items()},
            },
        }
    if not diagnostics:
        return result

    from .storage import database

    result.update(disk=None, jobs=None)
    try:
        root = database.school_root()
        if root.is_symlink() or not root.is_dir() or (root / "quarantine").exists():
            return result
    except OSError:
        return result
    try:
        total, used, free = shutil.disk_usage(root)
        result["disk"] = {"total_bytes": total, "used_bytes": used, "free_bytes": free}
    except OSError:
        pass
    try:
        path = root / "school_learning.sqlite3"
        if path.is_file() and not path.is_symlink():
            result["jobs"] = _jobs(path, database.now().isoformat())
    except (OSError, sqlite3.Error):
        pass
    return result
