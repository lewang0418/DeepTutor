"""Small school transaction fixture. Only the upstream assignment and clock are doubles."""

from contextlib import contextmanager
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
import sqlite3
from types import SimpleNamespace

import pytest

from deeptutor.school_learning import security
from deeptutor.school_learning.application import assignment_service, lessons
from deeptutor.school_learning.contracts.assignments import (
    AssignmentObjective,
    AssignmentScope,
    ScopedSource,
    TimeBalance,
)
from deeptutor.school_learning.domain import learning_time
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.security import privacy
from deeptutor.school_learning.storage import database


@pytest.fixture(name="lesson_db")
def lesson_database(monkeypatch, tmp_path):
    path = tmp_path / "lesson.sqlite"
    situation = SimpleNamespace(
        now=datetime(2026, 1, 1, 12, tzinfo=UTC),
        enabled=True,
        english=True,
        reasoning=True,
        progress=True,
        observed=False,
        diagram=False,
        scope_version=1,
        concept="unit_comparison",
        stopped=False,
        can_continue=False,
        mode="strict",
        events=[],
        suggestions=[],
    )

    @contextmanager
    def transaction(*, write=True):
        db = sqlite3.connect(path)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            with db:
                db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                yield db
        finally:
            db.close()

    with transaction() as db:
        db.executescript("""
            CREATE TABLE school_students(student_id TEXT PRIMARY KEY);
            CREATE TABLE school_assignments(assignment_id TEXT PRIMARY KEY);
            CREATE TABLE school_assignment_objectives(objective_id TEXT PRIMARY KEY);
            INSERT INTO school_students VALUES ('emma'),('oliver');
            INSERT INTO school_assignments VALUES ('fractions'),('other');
            INSERT INTO school_assignment_objectives VALUES ('skill');
        """)
        migrations = (
            Path(__file__).resolve().parents[3] / "deeptutor/school_learning/storage/migrations"
        )
        for file in sorted(migrations.glob("00[45]_*.sql")):
            db.executescript(file.read_text())

    def require_student(db, student_id):
        if not situation.enabled or student_id not in {"emma", "oliver"}:
            raise SchoolError("ACCESS_DENIED")

    def scope(db, student_id, assignment_id, scope_version=None):
        require_student(db, student_id)
        if student_id != "emma" or assignment_id != "fractions":
            raise SchoolError("RESOURCE_NOT_FOUND", 404)
        if scope_version is not None and scope_version != situation.scope_version:
            raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
        return AssignmentScope(
            student_id=student_id,
            assignment_id=assignment_id,
            scope_version=situation.scope_version,
            book_id="book",
            book_title="Matematiikka 4",
            deadline=date(2026, 1, 2),
            english=situation.english,
            objectives=[
                AssignmentObjective(
                    objective_id="skill",
                    goal="Osaan verrata murtolukuja.",
                    concept=situation.concept,
                    target=3,
                    recall_days=2,
                )
            ],
            sources=[
                ScopedSource(
                    page_id="page42",
                    revision=1,
                    printed=42,
                    section="Murtoluvut",
                    text="Murtoluvut ja yhtä suuret osat",
                    objective_ids=["skill"],
                ),
                ScopedSource(
                    page_id="p43",
                    revision=2,
                    printed=43,
                    section="Muu",
                    text="EXCLUDED_OTHER_SKILL",
                    objective_ids=["other"],
                ),
            ],
        )

    def balance(db, student_id, assignment_id):
        return TimeBalance(
            mode=situation.mode,
            remaining_seconds=0 if situation.stopped else 900,
            used_seconds=900 if situation.stopped else 0,
            allowance_seconds=900,
            can_continue=situation.can_continue,
            stopped=situation.stopped,
            extension_seconds=0,
        )

    def practice(*args):
        if situation.stopped:
            raise SchoolError("LEARNING_TIME_EXHAUSTED")
        return balance(*args)

    monkeypatch.setattr(assignment_service, "resolve_scope", scope)
    monkeypatch.setattr(learning_time, "end_practice", lambda *a: None)
    monkeypatch.setattr(learning_time, "balance", balance)
    monkeypatch.setattr(learning_time, "require_practice", practice)
    monkeypatch.setattr(security, "require_student", require_student)
    monkeypatch.setattr(security, "settings", lambda db, sid: situation)
    monkeypatch.setattr(database, "now", lambda: situation.now)
    monkeypatch.setattr(privacy, "cutoff", lambda db, sid: situation.now - timedelta(days=90))
    monkeypatch.setattr(database, "transaction", transaction)

    def no_dispatch(*args):
        raise SchoolError("PROCESSING_DENIED")

    monkeypatch.setattr(lessons, "authorized_config", no_dispatch)
    monkeypatch.setattr(lessons, "record_evidence", lambda *a, **kw: [])
    monkeypatch.setattr(lessons, "claim_observed", lambda *a: situation.observed)
    situation.transaction = transaction
    return situation


def publish_lesson(family, monkeypatch, mode="strict"):
    """Build two real verified synthetic regions, keeping neighbouring content excluded."""
    from tests.school_learning.assignment_fixtures import material, plan, top

    book = material(family, monkeypatch, start=42, end=43)
    configuration = plan(mode=mode) | {"selection": {"regions": [top(page) for page in book.pages]}}
    return publish_book(family, book, configuration)


def publish_book(family, book, configuration):
    from uuid import uuid4

    parent = family.as_user("alex")
    draft = parent.post(
        f"/students/{family.ids['emma']}/assignments",
        json={"request_id": uuid4().hex, "book_id": book.book.book_id, "plan": configuration},
    )
    assert draft.status_code == 200, draft.text
    data = draft.json()
    path = "/assignments/" + data["assignment_id"]
    checked = parent.post(path + "/preview", json={"version": data["version"]})
    assert checked.is_success, checked.text
    preview = checked.json()
    published = parent.post(
        path + "/publish", json={"version": preview["version"], "preview_id": preview["preview_id"]}
    )
    assert published.is_success, published.text
    return path, published.json(), book
