"""Parental controls for academic records, independent of host account preferences."""

from datetime import datetime, timedelta
import json
from sqlite3 import Connection
from typing import Any

from deeptutor.school_learning.contracts.family import CollectionPolicy, SchoolPreferences, Settings
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage import database

DEFAULT_PREFERENCES = SchoolPreferences(
    age=10, grade=4, language="fi", english=True, daily_minutes=None, objective="Murtoluvut"
)
DEFAULT_CONTROLS = CollectionPolicy(
    progress=True, reasoning=True, suggestions=True, retention_days=90
)


def settings(db: Connection, student_id: str) -> Settings:
    row = db.execute(
        "SELECT preferences,controls FROM school_students WHERE student_id=?", (student_id,)
    ).fetchone()
    if not row:
        raise SchoolError("ACCESS_DENIED")
    return Settings.model_validate(
        {
            **DEFAULT_PREFERENCES.model_dump(),
            **json.loads(row["preferences"]),
            **DEFAULT_CONTROLS.model_dump(),
            **json.loads(row["controls"]),
        }
    )


def preferences(db: Connection, student_id: str) -> SchoolPreferences:
    return SchoolPreferences.model_validate(
        settings(db, student_id).model_dump(include=set(SchoolPreferences.model_fields))
    )


def controls(db: Connection, student_id: str) -> CollectionPolicy:
    return CollectionPolicy.model_validate(
        settings(db, student_id).model_dump(include=set(CollectionPolicy.model_fields))
    )


def limits(db: Connection, student_id: str) -> dict[str, str]:
    # Offline recovery can also read a pre-v3 installation before migrating it.
    if not db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='school_privacy_limits'"
    ).fetchone():
        return {}
    return dict(
        db.execute(
            "SELECT category,marker FROM school_privacy_limits WHERE student_id=?", (student_id,)
        )
    )


def cutoff(db: Connection, student_id: str) -> datetime:
    before = database.now() - timedelta(days=settings(db, student_id).retention_days)
    floor = limits(db, student_id).get("expiry")
    return max(before, datetime.fromisoformat(floor)) if floor else before


def cleanup(db: Connection, student_id: str) -> None:
    from deeptutor.school_learning import assignments, lessons, mastery, textbooks

    before = cutoff(db, student_id)
    mastery.retire(db, student_id, before)
    lessons.retire(db, student_id, before)
    assignments.retire(db, student_id, before)
    textbooks.retire(db, student_id, before)
    db.execute(
        "DELETE FROM school_events WHERE student_id=? AND occurred_at<=?",
        (student_id, before.isoformat()),
    )


def record_event(db: Connection, student_id: str, event_id: str, category: str, value: str) -> bool:
    policy = settings(db, student_id)
    allowed = {
        "progress": policy.progress,
        "reasoning": policy.reasoning,
        "diagram": policy.suggestions,
    }
    if not allowed.get(category) or len(value) > 512 or not event_id:
        return False
    return bool(
        db.execute(
            """INSERT OR IGNORE INTO school_events
       (student_id,event_id,category,value,occurred_at) VALUES (?,?,?,?,?)""",
            (student_id, event_id, category, value, database.now().isoformat()),
        ).rowcount
    )


def recent_events(db: Connection, student_id: str) -> list[dict[str, Any]]:
    rows = db.execute(
        """SELECT event_id,category,value,occurred_at FROM school_events
        WHERE student_id=? AND occurred_at>? ORDER BY occurred_at DESC""",
        (student_id, cutoff(db, student_id).isoformat()),
    )
    return [dict(row) for row in rows]


def suggest_diagram(db: Connection, student_id: str) -> None:
    policy = settings(db, student_id)
    if not policy.diagram and policy.suggestions:
        db.execute(
            """DELETE FROM school_events WHERE student_id=? AND event_id='diagram'
                       AND occurred_at<=?""",
            (student_id, cutoff(db, student_id).isoformat()),
        )
        record_event(db, student_id, "diagram", "diagram", "pending")


def pending_diagram(db: Connection, student_id: str) -> bool:
    return bool(
        db.execute(
            """SELECT 1 FROM school_events WHERE student_id=? AND event_id='diagram'
                              AND category='diagram' AND occurred_at>?""",
            (student_id, cutoff(db, student_id).isoformat()),
        ).fetchone()
    )
