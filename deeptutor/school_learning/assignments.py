"""Retire elapsed activity and abandoned reviews while preserving parental assignments."""

from datetime import datetime
from sqlite3 import Connection
from zoneinfo import ZoneInfo


def retire(db: Connection, student_id: str, before: datetime) -> None:
    milliseconds = int(before.timestamp() * 1000)
    day = before.astimezone(ZoneInfo("Europe/Helsinki")).date().isoformat()
    for table, field, cutoff in (
        ("school_activity_devices", "last_seen_ms", milliseconds),
        ("school_activity_clock", "accounted_ms", milliseconds),
        ("school_activity_days", "day", day),
        ("school_assignment_previews", "created_at", before.isoformat()),
    ):
        # A daily total expires when its local calendar day has ended.
        comparison = "<" if field == "day" else "<="
        db.execute(
            f"""DELETE FROM {table} WHERE {field}{comparison}? AND assignment_id IN
                    (SELECT assignment_id FROM school_assignments WHERE student_id=?)""",
            (cutoff, student_id),
        )
