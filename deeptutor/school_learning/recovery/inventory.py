"""Offline inventory of the private data root and registered workspaces."""

from collections.abc import Iterator
from contextlib import closing
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import sqlite3

SCHOOL = Path("system/school-learning")
STORE = SCHOOL / "school_learning.sqlite3"


class RecoveryError(ValueError):
    """No personal information in command errors."""


def check(ok: object, message: str = "Recovery verification failed") -> None:
    if not ok:
        raise RecoveryError(message)


def require_isolated(target: Path, source: Path) -> None:
    """Reject nested destinations, including aliases on case-insensitive volumes."""
    target, source = target.resolve(), source.resolve()
    message = "Use an isolated destination outside the runtime and registered workspaces"
    check(not target.is_relative_to(source) and not source.is_relative_to(target), message)
    if source.is_dir():
        for parent in target.parents:
            if parent.is_dir():
                check(not parent.samefile(source), message)


@dataclass
class Report:
    files: int
    workspaces: int
    students: int = 0
    links: int = 0
    version: int = 0
    retained_rows: int = 0
    expires: str | None = None


def readonly(path: Path) -> sqlite3.Connection:
    check(path.is_file() and not path.is_symlink(), "Missing private database")
    for suffix in ("-wal", "-journal"):
        extra = path.with_name(path.name + suffix)
        check(
            not extra.exists() or extra.stat().st_size == 0,
            "Stop writers and close outstanding transactions first",
        )
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    db.row_factory = sqlite3.Row
    return db


def registrations(data: Path) -> Iterator[tuple[Path, list[dict]]]:
    for pattern in (
        "user/.runtime/workspaces.sqlite3",
        "users/*/user/.runtime/workspaces.sqlite3",
        "partners/*/user/.runtime/workspaces.sqlite3",
        "partners/*/workspace/user/.runtime/workspaces.sqlite3",
        "partners/*/users/*/workspace/user/.runtime/workspaces.sqlite3",
    ):
        for catalog in sorted(data.glob(pattern)):
            with closing(readonly(catalog)) as db:
                rows = []
                for row in db.execute("SELECT id,payload FROM workspaces ORDER BY id"):
                    item = json.loads(row["payload"])
                    check(item["workspace_id"] == row["id"] and item["owner_id"])
                    check(Path(item["path"]).is_absolute())
                    rows.append(item)
                yield catalog, rows


def root_map(data: Path, allowed: list[Path]) -> tuple[dict[str, Path], int]:
    roots = {"data": data.resolve(strict=True)}
    count = 0
    external = set()
    for _, rows in registrations(data):
        for row in rows:
            count += 1
            directory = Path(row["path"])
            check(not directory.is_symlink() and directory.is_dir(), "Workspace missing or linked")
            path = directory.resolve(strict=True)
            if not path.is_relative_to(roots["data"]):
                check(not roots["data"].is_relative_to(path), "Overlapping workspace")
                external.add(path)
    check(
        external == {path.resolve(strict=True) for path in allowed},
        "Supply every external registration as --workspace",
    )
    for index, path in enumerate(sorted(external)):
        if not any(path.is_relative_to(base) for base in roots.values()):
            roots[f"external/{index}"] = path
    return roots, count


def entries(roots: dict[str, Path]) -> Iterator[tuple[str, Path]]:
    def failure(error: OSError) -> None:
        raise error

    for prefix, root in roots.items():
        check(root.is_dir() and not root.is_symlink())
        for base, dirs, files in os.walk(root, onerror=failure):
            folder = Path(base)
            dirs.sort()
            for item in [folder, *(folder / f for f in sorted(files))]:
                check(
                    not item.is_symlink() and (item.is_dir() or item.is_file()),
                    "Unsupported linked or special file",
                )
                yield (Path(prefix) / item.relative_to(root)).as_posix(), item
            check(
                not any((folder / f).is_symlink() for f in dirs),
                "Linked directories are not supported",
            )


def inventory(roots: dict[str, Path]) -> dict[str, str | None]:
    result: dict[str, str | None] = {}
    for name, file in entries(roots):
        if file.is_dir():
            result[name] = None
        else:
            with file.open("rb") as stream:
                result[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    return result


def rebase(target: Path, mapping: dict[str, str]) -> None:
    """Only point copied catalogues at the isolated folders, never the originals."""

    def relocate(old: str) -> str:
        for folder, original in mapping.items():
            source = Path(old)
            if source.is_relative_to(original):
                new = (target / folder / source.relative_to(original)).resolve()
                check(new.is_relative_to(target) and new.is_dir())
                return str(new)
        raise RecoveryError("Unregistered workspace")

    for path, rows in registrations(target / "data"):
        with closing(sqlite3.connect(path)) as db, db:
            for row in rows:
                row["path"] = relocate(row["path"])
                db.execute(
                    "UPDATE workspaces SET payload=? WHERE id=?",
                    (json.dumps(row, ensure_ascii=False), row["workspace_id"]),
                )
            # A user-configured default workspace root may point outside all
            # registrations. Future creations must stay inside the new home.
            if db.execute("SELECT 1 FROM metadata WHERE key='root'").fetchone():
                private_root = path.parent / "restored-workspaces"
                private_root.mkdir(mode=0o700, exist_ok=True)
                db.execute(
                    "UPDATE metadata SET value=? WHERE key='root'",
                    (json.dumps(str(private_root)),),
                )
            check(db.execute("PRAGMA integrity_check").fetchone()[0] == "ok")


def _identifier(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def columns(db: sqlite3.Connection) -> dict[str, tuple[str, ...]]:
    """Remember the exact fields visible in each original table, even when empty."""
    return {
        name: tuple(
            field[0]
            for field in db.execute("SELECT * FROM " + _identifier(name) + " LIMIT 0").description
        )
        for (name,) in db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
    }


def records(
    db: sqlite3.Connection, *, projection: dict[str, tuple[str, ...]] | None = None
) -> dict[str, list[str]]:
    """Compare every retained value, including correctly repeated rows."""
    check(db.execute("PRAGMA integrity_check").fetchall()[0][0] == "ok")
    check(not db.execute("PRAGMA foreign_key_check").fetchone())
    actual = columns(db)
    if projection is not None:
        # SQLite can interpret a missing double-quoted identifier as a string.
        # Check names explicitly before reading the pre-upgrade columns.
        check(
            all(
                name in actual and set(fields).issubset(actual[name])
                for name, fields in projection.items()
            ),
            "School migration removed a retained table or column",
        )
    result = {}
    for name, fields in (actual if projection is None else projection).items():
        selected = ",".join(_identifier(field) for field in fields)
        result[name] = sorted(
            hashlib.sha256(repr(tuple(row)).encode()).hexdigest()
            for row in db.execute(f"SELECT {selected} FROM {_identifier(name)}")
        )
    return result
