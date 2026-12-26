"""One private pilot database. Connections are owned by the request or job."""

from collections.abc import Iterator
from contextlib import closing, contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
import re
import sqlite3
from uuid import uuid4

from deeptutor.multi_user import paths
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.operations import Event, Timing, count, timed

_restoring: ContextVar[Path | None] = ContextVar("school_recovery_root", default=None)


@contextmanager
def offline_copy(directory: Path) -> Iterator[None]:
    """Keep cleanup in a quarantined copy, including all feature-owned assets."""
    if not (directory / "quarantine").is_file():
        raise SchoolError("SCHOOL_OFFLINE", 503)
    token = _restoring.set(directory)
    try:
        yield
    finally:
        _restoring.reset(token)


def in_offline_copy() -> bool:
    """Only the isolated, quarantined recovery destination has no active writers."""
    return _restoring.get() is not None


def now() -> datetime:
    return datetime.now(timezone.utc)


def new_id() -> str:
    return uuid4().hex


def school_root() -> Path:
    return _restoring.get() or paths.SYSTEM_ROOT / "school-learning"


def asset_dir(student_id: str) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", student_id):
        raise SchoolError("ACCESS_DENIED")
    parent = school_root() / "assets"
    if parent.is_symlink() or (parent / student_id).is_symlink():
        raise SchoolError("SCHOOL_STORAGE_UNAVAILABLE", 503)
    return parent / student_id


@lru_cache(maxsize=1)
def migrations() -> tuple[tuple[int, str], ...]:
    scripts = sorted(Path(__file__).with_name("migrations").glob("[0-9][0-9][0-9]_*.sql"))
    result = tuple((int(path.name[:3]), path.read_text(encoding="utf-8")) for path in scripts)
    if not result or len({version for version, _ in result}) != len(result):
        raise SchoolError("SCHOOL_SCHEMA_INVALID", 503)
    return result


def migrate(db: sqlite3.Connection, *, verified_upgrade: bool = False) -> None:
    """Only initialize empty stores online. Existing databases require offline verification."""
    scripts = migrations()
    target = scripts[-1][0]
    if db.execute("PRAGMA user_version").fetchone()[0] == target:
        return
    db.execute("BEGIN IMMEDIATE")
    try:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version == target:
            db.rollback()
            return
        if version and (not verified_upgrade or version not in dict(scripts)):
            raise SchoolError("SCHOOL_UPGRADE_REQUIRED", 503)
        if not version and db.execute("SELECT 1 FROM sqlite_master WHERE type='table'").fetchone():
            raise SchoolError("SCHOOL_SCHEMA_INVALID", 503)
        for number, script in scripts:
            if number <= version:
                continue
            # executescript would implicitly commit the migration transaction.
            statement = ""
            for char in script:
                statement += char
                if char == ";" and sqlite3.complete_statement(statement):
                    db.execute(statement)
                    statement = ""
            if any(
                line.strip() and not line.lstrip().startswith("--")
                for line in statement.splitlines()
            ):
                raise SchoolError("SCHOOL_SCHEMA_INVALID", 503)
            db.execute(f"PRAGMA user_version={number}")
        if db.execute("PRAGMA foreign_key_check").fetchone():
            raise SchoolError("SCHOOL_SCHEMA_INVALID", 503)
        db.commit()
    except BaseException:
        db.rollback()
        raise


@contextmanager
def transaction(*, write: bool = True) -> Iterator[sqlite3.Connection]:
    """Bound lock waits. SQLite rollback journals avoid concurrent WAL on older hosts."""
    root = school_root()
    if root.is_symlink() or (root / "quarantine").exists():
        raise SchoolError("SCHOOL_OFFLINE", 503)
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    file = root / "school_learning.sqlite3"
    if file.is_symlink():
        raise SchoolError("SCHOOL_OFFLINE", 503)
    if not file.exists():
        file.touch(mode=0o600, exist_ok=True)
    with closing(sqlite3.connect(file, timeout=3.0, isolation_level=None)) as db:
        db.row_factory = sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA secure_delete=ON")
            if db.execute("PRAGMA journal_mode").fetchone()[0] != "delete":
                raise SchoolError("UNSUPPORTED_JOURNAL", 503)
            migrate(db)
            if not write:
                db.execute("PRAGMA query_only=ON")
            with db:
                with timed(Timing.DB_WAIT):
                    db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                yield db
        except sqlite3.OperationalError as error:
            code = getattr(error, "sqlite_errorcode", 0) & 0xFF
            if code in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                count(Event.DB_BUSY)
            raise
