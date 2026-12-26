"""Retention hook for the family controls. Award records cascade from their evidence."""

from datetime import datetime, timezone
from sqlite3 import Connection

from deeptutor.school_learning import security
from deeptutor.school_learning.application import rewards
from deeptutor.school_learning.storage import evidence


def clear_progress(db: Connection, student_id: str) -> None:
    """Reapply an earlier opt-out, even if new progress recording is now enabled."""
    evidence.retire(db, student_id, datetime.max.replace(tzinfo=timezone.utc))


def clear_reasoning(db: Connection, student_id: str) -> None:
    """Erase derived observations while retaining the academic verdicts."""
    evidence.clear_reasoning(db, student_id)


def retire(db: Connection, student_id: str, before: datetime) -> None:
    policy = security.settings(db, student_id)
    if not policy.progress:
        clear_progress(db, student_id)
        return
    rewards.retain(db, student_id, before)
    evidence.retire(db, student_id, before)
    if not policy.reasoning:
        clear_reasoning(db, student_id)
