"""Simulate overlapping devices through Helsinki midnight and clock changes."""

from datetime import datetime, timedelta, timezone
import json
from zoneinfo import ZoneInfo

from pydantic import ValidationError
import pytest

from deeptutor.school_learning.contracts.assignments import Activity, TimePolicy
from deeptutor.school_learning.domain import learning_time as timer
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage import database


@pytest.fixture
def clock(tmp_path, monkeypatch):
    stamp = [datetime(2026, 1, 7, 8, 0, tzinfo=timezone.utc)]
    monkeypatch.setattr(database, "now", lambda: stamp[0])
    monkeypatch.setattr(database, "school_root", lambda: tmp_path / "secure")
    with database.transaction() as db:
        for student in ("emma", "leo"):
            db.execute("INSERT INTO school_students(student_id) VALUES(?)", (student,))
            db.execute(
                "INSERT INTO school_books(book_id,student_id,title,edition,grade,subject,created_at) VALUES(?,?,'Math','',4,'mathematics',?)",
                (student, student, stamp[0].isoformat()),
            )
            for mode in ("strict", "flexible", "limited"):
                policy = TimePolicy(
                    mode=mode,
                    allowance_seconds=900,
                    extension_seconds=300 if mode == "limited" else 0,
                )
                db.execute(
                    """INSERT INTO school_assignments
                  (assignment_id,student_id,book_id,parent_id,relationship_id,request_id,fingerprint,status,version,scope_version,plan,scope,created_at)
                  VALUES (?,?,?,'alex','link',?,'test','published',1,1,?,'[]',?)""",
                    (
                        student + mode,
                        student,
                        student,
                        student + mode,
                        json.dumps({"policy": policy.model_dump()}),
                        stamp[0].isoformat(),
                    ),
                )
        yield db, stamp


def test_policy_is_separate_from_duration_and_client_time_is_rejected():
    for value in (0, -5, False, 30, 61, 24 * 60 * 60):
        with pytest.raises(ValidationError):
            TimePolicy(mode="strict", allowance_seconds=value)
    for value in (0, -60, None):
        with pytest.raises(ValidationError):
            TimePolicy(mode="limited", allowance_seconds=900, extension_seconds=value)
    assert (
        TimePolicy(mode="flexible", allowance_seconds=900, extension_seconds=300).extension_seconds
        == 0
    )
    with pytest.raises(ValidationError):
        Activity.model_validate(
            {"device_id": "tablet", "scope_version": 1, "active": True, "now": "yesterday"}
        )


def pulse(db, aid="emmastrict", device="tab", active=True):
    return timer.heartbeat(db, "emma", aid, device, active)


def test_two_devices_union_not_sum_and_stale_device_expiry(clock):
    db, stamp = clock
    for elapsed in range(0, 721, 15):
        if elapsed <= 600:
            pulse(db, active=elapsed < 600)
        if elapsed >= 300:
            pulse(db, device="laptop", active=elapsed < 720)
        if elapsed < 720:
            stamp[0] += timedelta(seconds=15)
    result = timer.balance(db, "emma", "emmastrict")
    assert result.used_seconds == 720 and result.remaining_seconds == 180
    for _ in range(5):
        assert pulse(db, active=False) == result
    assert timer.balance(db, "leo", "leostrict").used_seconds == 0
    assert timer.balance(db, "emma", "emmaflexible").used_seconds == 0
    with pytest.raises(SchoolError):
        timer.balance(db, "leo", "emmastrict")
    pulse(db)
    stamp[0] += timedelta(hours=1)
    assert (
        timer.balance(db, "emma", "emmastrict").used_seconds == 720 + timer.ACTIVITY_TIMEOUT_SECONDS
    )
    assert pulse(db).used_seconds == 720 + timer.ACTIVITY_TIMEOUT_SECONDS


@pytest.mark.parametrize("mode", ["strict", "flexible", "limited"])
def test_hard_boundary_and_opt_in_extension_do_not_restart_on_reconnect(clock, mode):
    db, stamp = clock
    aid = "emma" + mode
    for elapsed in range(0, 901, 15):
        status = pulse(db, aid)
        if elapsed < 900:
            assert not status.stopped
            stamp[0] += timedelta(seconds=15)
    assert status.used_seconds == 900 and status.stopped and status.remaining_seconds == 0
    with pytest.raises(SchoolError) as err:
        timer.require_practice(db, "emma", aid)
    assert err.value.code == "LEARNING_TIME_EXHAUSTED"
    stamp[0] += timedelta(minutes=3)
    if mode == "strict":
        assert not status.can_continue
        with pytest.raises(SchoolError):
            timer.continue_practice(db, "emma", aid)
        assert pulse(db, aid, device="other").stopped
        return
    assert status.can_continue
    extra = timer.continue_practice(db, "emma", aid)
    assert extra.used_seconds == 900 and not extra.stopped
    assert extra.remaining_seconds == (None if mode == "flexible" else 300)
    assert timer.continue_practice(db, "emma", aid) == extra
    for i in range(0, 316, 15):
        result = pulse(db, aid, device="other")
        stamp[0] += timedelta(seconds=15)
    if mode == "limited":
        assert result.stopped and result.used_seconds == 1200 and not result.can_continue
        with pytest.raises(SchoolError):
            timer.continue_practice(db, "emma", aid)
    else:
        assert result.used_seconds == 1215 and result.remaining_seconds is None


@pytest.mark.parametrize("day", ["2026-03-28", "2026-10-24"])
def test_midnight_and_both_helsinki_dst_transitions(clock, day):
    db, stamp = clock
    zone = ZoneInfo("Europe/Helsinki")
    stamp[0] = (
        datetime.fromisoformat(day + "T23:59:52").replace(tzinfo=zone).astimezone(timezone.utc)
    )
    pulse(db)
    stamp[0] += timedelta(seconds=20)
    assert pulse(db).used_seconds == 12
    assert [
        row[0] for row in db.execute("SELECT used_ms FROM school_activity_days ORDER BY day")
    ] == [8000, 12000]
    pulse(db, active=False)
    stamp[0] = stamp[0].replace(hour=0, minute=59, second=50) + timedelta(days=1)
    pulse(db)
    hour_before = stamp[0].astimezone(zone).hour
    stamp[0] += timedelta(seconds=20)
    hour_after = stamp[0].astimezone(zone).hour
    assert (hour_before, hour_after) in {(2, 4), (3, 3)}
    assert pulse(db).used_seconds == 32
    stamp[0] += timedelta(days=1)
    assert timer.balance(db, "emma", "emmastrict").used_seconds == 0


def test_read_only_projection_and_server_observed_work(clock):
    db, stamp = clock
    assert timer.require_practice(db, "emma", "emmastrict").used_seconds == 0
    stamp[0] += timedelta(seconds=15)
    pulse(db, active=False)
    stamp[0] += timedelta(minutes=5)
    db.execute("PRAGMA query_only=ON")
    try:
        assert timer.balance(db, "emma", "emmastrict").used_seconds == 15
        assert timer.require_practice(db, "emma", "emmastrict").used_seconds == 15
        stamp[0] += timedelta(seconds=10)
        assert timer.balance(db, "emma", "emmastrict").used_seconds == 15
    finally:
        db.execute("PRAGMA query_only=OFF")


def test_close_api_session_retires_only_synthetic_activity(clock):
    db, stamp = clock
    timer.require_practice(db, "emma", "emmastrict")
    stamp[0] += timedelta(seconds=5)
    timer.end_practice(db, "emma", "emmastrict")
    stamp[0] += timedelta(minutes=1)
    assert timer.balance(db, "emma", "emmastrict").used_seconds == 5
    pulse(db, device="laptop")
    stamp[0] += timedelta(seconds=5)
    timer.end_practice(db, "emma", "emmastrict")
    stamp[0] += timedelta(seconds=10)
    assert timer.balance(db, "emma", "emmastrict").used_seconds == 20
