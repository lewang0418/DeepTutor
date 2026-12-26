"""Private source cleanup. Approved learning materials require explicit removal."""

from datetime import datetime
import re
import sqlite3

from deeptutor.school_learning.storage import database
from deeptutor.school_learning.storage import textbooks as store


def retire(db: sqlite3.Connection, student_id: str, before: datetime) -> None:
    """Retain the original for a book with verified pages. Remove stale draft assets."""
    expired = store.expire(db, student_id, before.isoformat())
    if not (database.asset_dir(student_id) / "textbooks").is_dir():
        return
    root = store.material_dir(student_id)
    for key in expired:
        store.asset(root, key).unlink(missing_ok=True)

    # A live worker can have uncommitted output. Restored files have fresh
    # timestamps and no worker can own staging in the quarantined destination.
    offline = database.in_offline_copy()
    protected = store.protected_keys(db, student_id)
    for entry in root.iterdir():
        if entry.is_symlink() or entry.name in protected:
            continue
        try:
            if not offline and entry.stat().st_mtime > before.timestamp():
                continue
            if re.fullmatch(r"[a-f0-9]{32}", entry.name) and entry.is_file():
                entry.unlink(missing_ok=True)
            elif re.fullmatch(r"render-[a-z0-9_]{8}", entry.name) and entry.is_dir():
                for fragment in entry.iterdir():
                    if (
                        re.fullmatch(r"[a-f0-9]{32}", fragment.name)
                        and not fragment.is_symlink()
                        and fragment.is_file()
                    ):
                        fragment.unlink(missing_ok=True)
                if not any(entry.iterdir()):
                    entry.rmdir()
        except FileNotFoundError:
            continue
