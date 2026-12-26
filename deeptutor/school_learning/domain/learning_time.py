"""One authoritative school clock per learner and assignment, across devices."""

from dataclasses import dataclass
from datetime import datetime, time, timedelta
from sqlite3 import Connection
from zoneinfo import ZoneInfo

from deeptutor.school_learning.contracts.assignments import TimeBalance, TimePolicy
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage import database

ACTIVITY_TIMEOUT_SECONDS = 45
_ZONE = ZoneInfo("Europe/Helsinki")
_SERVER = "*"


def local_today():
    return database.now().astimezone(_ZONE).date()


@dataclass
class _Day:
    date: str
    policy: TimePolicy
    used_ms: int = 0
    continued: bool = False

    def cap_ms(self) -> int | None:
        if self.continued and self.policy.mode == "flexible":
            return None
        extra = self.policy.extension_seconds if self.continued else 0
        return (self.policy.allowance_seconds + extra) * 1000

    def report(self) -> TimeBalance:
        cap = self.cap_ms()
        stopped = cap is not None and self.used_ms >= cap
        return TimeBalance(
            mode=self.policy.mode,
            used_seconds=self.used_ms // 1000,
            allowance_seconds=self.policy.allowance_seconds,
            extension_seconds=self.policy.extension_seconds,
            can_continue=stopped and self.policy.mode != "strict" and not self.continued,
            stopped=stopped,
            remaining_seconds=None if cap is None else max(0, (cap - self.used_ms + 999) // 1000),
        )


def _read_day(db: Connection, assignment_id: str, date: str, policy: TimePolicy) -> _Day:
    row = db.execute(
        "SELECT used_ms,continued FROM school_activity_days WHERE assignment_id=? AND day=?",
        (assignment_id, date),
    ).fetchone()
    return _Day(date, policy, row[0], bool(row[1])) if row else _Day(date, policy)


def _save_day(db: Connection, assignment_id: str, day: _Day) -> None:
    db.execute(
        """INSERT INTO school_activity_days(assignment_id,day,used_ms,continued) VALUES(?,?,?,?)
                 ON CONFLICT(assignment_id,day) DO UPDATE SET used_ms=excluded.used_ms,continued=excluded.continued""",
        (assignment_id, day.date, day.used_ms, day.continued),
    )


def _project(
    db: Connection, student_id: str, assignment_id: str, *, settle: bool
) -> tuple[_Day, int]:
    row = db.execute(
        """SELECT json_extract(plan,'$.policy'),zone,
                         (SELECT accounted_ms FROM school_activity_clock WHERE assignment_id=a.assignment_id),
                         (SELECT max(last_seen_ms) FROM school_activity_devices WHERE assignment_id=a.assignment_id)
                      FROM school_assignments a WHERE student_id=? AND assignment_id=? AND status='published'""",
        (student_id, assignment_id),
    ).fetchone()
    if not row or not row[0] or row[1] != _ZONE.key:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    policy = TimePolicy.model_validate_json(row[0])
    now = int(database.now().timestamp() * 1000)
    # Do not let a host clock adjustment re-charge an interval already counted.
    accounted = row[2] if row[2] is not None else now
    now = max(now, accounted)
    today = datetime.fromtimestamp(now / 1000, _ZONE).date()
    current = _read_day(db, assignment_id, today.isoformat(), policy)
    # Device activity always begins at a server observation. Up to the next
    # observation their union is one interval ending at the latest live cutoff.
    until = min(now, row[3] + ACTIVITY_TIMEOUT_SECONDS * 1000) if row[3] is not None else accounted
    while accounted < until:
        local_day = datetime.fromtimestamp(accounted / 1000, _ZONE).date()
        tomorrow = datetime.combine(local_day + timedelta(days=1), time.min, tzinfo=_ZONE)
        end = min(until, int(tomorrow.timestamp() * 1000))
        day = (
            current
            if local_day == today
            else _read_day(db, assignment_id, local_day.isoformat(), policy)
        )
        day.used_ms += end - accounted
        cap = day.cap_ms()
        if cap is not None:
            day.used_ms = min(day.used_ms, cap)
        if settle:
            _save_day(db, assignment_id, day)
        accounted = end
    if settle:
        db.execute(
            """INSERT INTO school_activity_clock VALUES(?,?) ON CONFLICT(assignment_id)
                     DO UPDATE SET accounted_ms=excluded.accounted_ms""",
            (assignment_id, now),
        )
        db.execute(
            "DELETE FROM school_activity_devices WHERE assignment_id=? AND last_seen_ms<=?",
            (assignment_id, now - ACTIVITY_TIMEOUT_SECONDS * 1000),
        )
    return current, now


def balance(db: Connection, student_id: str, assignment_id: str) -> TimeBalance:
    return _project(db, student_id, assignment_id, settle=False)[0].report()


def current_usage(db: Connection) -> dict[str, tuple[str, int, bool]]:
    """Include activity since the last heartbeat without writing to an offline source."""
    usage = {}
    for student, key in db.execute(
        "SELECT student_id,assignment_id FROM school_assignments WHERE status='published'"
    ):
        day, _ = _project(db, student, key, settle=False)
        if day.used_ms or day.continued:
            usage[key] = (day.date, day.used_ms, day.continued)
    return usage


def heartbeat(
    db: Connection, student_id: str, assignment_id: str, device_id: str, active: bool
) -> TimeBalance:
    day, now = _project(db, student_id, assignment_id, settle=True)
    state = day.report()
    db.execute(
        "DELETE FROM school_activity_devices WHERE assignment_id=? AND device_id IN (?,?)",
        (assignment_id, device_id, _SERVER),
    )
    if state.stopped:
        db.execute("DELETE FROM school_activity_devices WHERE assignment_id=?", (assignment_id,))
    elif active:
        db.execute(
            "INSERT INTO school_activity_devices VALUES(?,?,?)", (assignment_id, device_id, now)
        )
    return state


def require_practice(db: Connection, student_id: str, assignment_id: str) -> TimeBalance:
    """Call after resolving current assignment scope, including on resume."""
    state = balance(db, student_id, assignment_id)
    if state.stopped:
        raise SchoolError("LEARNING_TIME_EXHAUSTED")
    if not db.execute("PRAGMA query_only").fetchone()[0]:
        observed = db.execute(
            """SELECT 1 FROM school_activity_devices
                WHERE assignment_id=? AND last_seen_ms>? LIMIT 1""",
            (
                assignment_id,
                int(database.now().timestamp() * 1000) - ACTIVITY_TIMEOUT_SECONDS * 1000,
            ),
        ).fetchone()
        if not observed:
            # Account for work begun through the API before a browser heartbeat.
            state = heartbeat(db, student_id, assignment_id, _SERVER, True)
            if state.stopped:
                raise SchoolError("LEARNING_TIME_EXHAUSTED")
    return state


def close_activity(db: Connection, student_id: str, assignment_id: str) -> None:
    _project(db, student_id, assignment_id, settle=True)
    db.execute("DELETE FROM school_activity_devices WHERE assignment_id=?", (assignment_id,))


def continue_practice(db: Connection, student_id: str, assignment_id: str) -> TimeBalance:
    day, _ = _project(db, student_id, assignment_id, settle=True)
    state = day.report()
    if day.continued and not state.stopped:
        return state
    if not state.can_continue:
        raise SchoolError("LEARNING_TIME_EXHAUSTED")
    day.continued = True
    _save_day(db, assignment_id, day)
    db.execute("DELETE FROM school_activity_devices WHERE assignment_id=?", (assignment_id,))
    return day.report()


def end_practice(db: Connection, student_id: str, assignment_id: str) -> None:
    """Settle an API-only practice pulse without closing another device's work."""
    _project(db, student_id, assignment_id, settle=True)
    db.execute(
        "DELETE FROM school_activity_devices WHERE assignment_id=? AND device_id=?",
        (assignment_id, _SERVER),
    )
