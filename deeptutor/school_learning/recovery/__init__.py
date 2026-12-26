"""Offline backup and verification into a new isolated root only."""

from collections.abc import Iterator
from contextlib import closing, contextmanager
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3
from zipfile import BadZipFile

from cryptography.fernet import Fernet, InvalidToken

from deeptutor.multi_user import paths
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.operations import Event, count
from deeptutor.school_learning.storage import database

from . import archive, policy
from .inventory import (
    SCHOOL,
    STORE,
    RecoveryError,
    Report,
    check,
    columns,
    readonly,
    rebase,
    records,
    require_isolated,
    root_map,
)
from .policy import capture as capture

__all__ = ["RecoveryError", "Report", "backup", "capture", "restore"]


def _report(header: dict) -> Report:
    return Report(
        files=sum(digest is not None for digest in header["files"].values()),
        workspaces=header["workspaces"],
        expires=header["expires"],
    )


@contextmanager
def _record_result(success: Event, failure: Event) -> Iterator[None]:
    try:
        yield
    except Exception:
        count(failure)
        raise
    else:
        count(success)


@_record_result(Event.BACKUP_OK, Event.BACKUP_FAILED)
def backup(
    data: Path,
    output: Path,
    key: bytes,
    workspaces: list[Path],
    *,
    kind: str = "daily",
    days: int | None = None,
) -> Report:
    check(kind in {"daily", "weekly", "upgrade"})
    check(days is None or days > 0)
    roots, count = root_map(data, workspaces)
    state = policy.current(data)
    limits = [item["retention_days"] for item in state["controls"].values()]
    if days or kind != "upgrade":
        limits.append(days or (7 if kind == "daily" else 28))
    at = database.now()
    header = {
        "format": "school-backup-1",
        "instance": state["instance"],
        "kind": kind,
        "at": at.isoformat(),
        "workspaces": count,
        "expires": (at + timedelta(days=min(limits))).isoformat() if limits else None,
    }
    if (data / STORE).is_file():
        with closing(readonly(data / STORE)) as db:
            records(db)
    archive.write(roots, output, Fernet(key), header)
    return _report(header)


def _verify_lesson_backfill(db: sqlite3.Connection) -> None:
    # Each retained answer, including a correction whose original expired,
    # must identify the same first submission. Unanswered work stays unlinked.
    check(
        not db.execute(
            """SELECT 1 FROM school_exercises e
               LEFT JOIN school_lesson_attempts a USING (exercise_id)
               WHERE e.first_attempt_id IS NOT COALESCE(a.correction_of, a.attempt_id)
               LIMIT 1"""
        ).fetchone(),
        "School migration changed first submission links",
    )
    check(
        not db.execute(
            "SELECT 1 FROM school_help_turns WHERE delivered IS NOT 0 LIMIT 1"
        ).fetchone(),
        "School migration changed help delivery",
    )


def _verify_store(data: Path, report: Report, state: dict, upgrade: bool) -> None:
    with database.offline_copy(data / SCHOOL), closing(sqlite3.connect(data / STORE)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA secure_delete=ON")
        previous = db.execute("PRAGMA user_version").fetchone()[0]
        before = records(db)
        retained = columns(db)
        database.migrate(db, verified_upgrade=upgrade)
        report.version = db.execute("PRAGMA user_version").fetchone()[0]
        check(
            records(db, projection=retained) == before,
            "School migration changed retained records",
        )
        if previous < 5 <= report.version and "school_exercises" in retained:
            _verify_lesson_backfill(db)
        with db:
            db.execute("BEGIN IMMEDIATE")
            policy.reconcile_school(db, state)
            if previous < 8 <= report.version:
                policy.upgrade_awards(db, state)
        expected = records(db)
        report.students = len(expected["school_students"])
        report.links = len(expected["school_links"])
        report.retained_rows = sum(len(rows) for rows in expected.values())
    for _ in range(2):
        with closing(readonly(data / STORE)) as restarted:
            check(restarted.execute("PRAGMA user_version").fetchone()[0] == report.version)
            check(records(restarted) == expected, "Retained records changed across restart")


_RESTORE_ERRORS = (
    OSError,
    ValueError,
    TypeError,
    KeyError,
    InvalidToken,
    SchoolError,
    BadZipFile,
    sqlite3.Error,
)


def _quarantine(target: Path) -> Path:
    target.mkdir(mode=0o700)
    marker = target / "data" / SCHOOL / "quarantine"
    marker.parent.mkdir(parents=True, mode=0o700)
    marker.touch(mode=0o600)
    return marker


@_record_result(Event.RESTORE_OK, Event.RESTORE_FAILED)
def restore(
    source: Path,
    target: Path,
    key: bytes,
    history: Path,
    receipt: str | None,
    *,
    upgrade: bool = False,
) -> Report:
    """Never overwrite the live runtime. A failed candidate stays in quarantine."""
    check(not target.is_symlink() and not target.exists(), "Use a new empty destination")
    target = target.resolve()
    require_isolated(target, paths.SYSTEM_ROOT.parent)
    data = target / "data"
    try:
        try:
            cipher = Fernet(key)
            header = archive.read(source, cipher)
        except _RESTORE_ERRORS:
            # Keep the existing failure marker for an unreadable snapshot.
            _quarantine(target)
            raise
        for root in header["roots"].values():
            require_isolated(target, Path(root))
        marker = _quarantine(target)
        report = _report(header)
        check(
            not report.expires or datetime.fromisoformat(report.expires) > database.now(),
            "Backup has expired",
        )
        state = policy.verified(history, receipt, cipher, header)
        check(not upgrade or header["kind"] == "upgrade", "Use a verified pre-upgrade backup")
        check(archive.read(source, cipher, target) == header)
        rebase(target, header["roots"])
        policy.reconcile_accounts(data, state)
        _verify_store(data, report, state, upgrade)
    except RecoveryError:
        raise
    except _RESTORE_ERRORS:
        raise RecoveryError("Recovery failed. The new copy remains offline.") from None
    marker.unlink()
    return report
