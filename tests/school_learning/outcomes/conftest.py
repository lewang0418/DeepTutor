"""Small relational fixture for the school outcome store. No host identities or user files."""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import sqlite3

import pytest

from deeptutor.school_learning.domain.evidence import Evidence


@pytest.fixture
def clock():
    return [datetime(2026, 11, 1, tzinfo=timezone.utc)]


@pytest.fixture
def database_file(tmp_path):
    path = tmp_path / "outcomes.sqlite3"
    db = sqlite3.connect(path)
    db.executescript("""
        CREATE TABLE school_students(student_id TEXT PRIMARY KEY);
        CREATE TABLE school_assignments(assignment_id TEXT PRIMARY KEY);
        CREATE TABLE school_assignment_objectives(objective_id TEXT PRIMARY KEY);
        INSERT INTO school_students VALUES ('child'), ('sibling');
        INSERT INTO school_assignments VALUES ('assignment'), ('other');
        INSERT INTO school_assignment_objectives VALUES ('halves'), ('quarters'), ('thirds');
    """)
    migrations = Path(__file__).parents[3] / "deeptutor/school_learning/storage/migrations"
    db.executescript((migrations / "006_mastery.sql").read_text())
    db.executescript((migrations / "008_rewards.sql").read_text())
    db.close()
    return path


@pytest.fixture
def db(database_file):
    connection = sqlite3.connect(database_file)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys=ON")
    yield connection
    connection.close()


@pytest.fixture
def event(clock):
    def factory(number, **overrides):
        args = {
            "attempt_id": f"answer-{number}",
            "student_id": "child",
            "assignment_id": "assignment",
            "scope_version": 1,
            "objective_id": "halves",
            "session_id": "session",
            "problem_id": f"question-{number}",
            "assessed_at": clock[0],
            "kind": "recall",
            "family": "unit_comparison",
            "correct": True,
            "reasoning": None,
            "translated": False,
            "helped": False,
            "label": "Mikä on nimittäjä?",
        }
        return Evidence(**{**args, **overrides})

    return factory


def approved(student_id="child", assignment_id="assignment", objective_id="halves"):
    from deeptutor.school_learning.contracts.assignments import AssignmentScope

    return AssignmentScope.model_validate(
        {
            "student_id": student_id,
            "assignment_id": assignment_id,
            "scope_version": 1,
            "book_id": "book",
            "book_title": "Murtoluvut",
            "deadline": "2026-11-06",
            "english": True,
            "objectives": [
                {
                    "objective_id": objective_id,
                    "goal": "Vertaa murtolukuja",
                    "concept": "unit_comparison",
                    "target": 3,
                    "recall_days": 2,
                }
            ],
            "sources": [
                {
                    "page_id": "p42",
                    "revision": 1,
                    "printed": 42,
                    "section": "Puolikas",
                    "text": "1/2",
                    "objective_ids": [objective_id],
                }
            ],
        }
    )


@pytest.fixture
def family(db, event, clock, monkeypatch):
    """Grant two explicit permissions on one learner and one reviewed assignment."""
    from types import SimpleNamespace

    from deeptutor.school_learning import security
    from deeptutor.school_learning.application import assignment_service, lessons, mastery
    from deeptutor.school_learning.domain import learning_time
    from deeptutor.school_learning.errors import SchoolError
    from deeptutor.school_learning.security import privacy
    from deeptutor.school_learning.storage import database

    scope = approved()
    state = SimpleNamespace(
        scope=scope,
        active=True,
        retention_days=30,
        floor=datetime.min.replace(tzinfo=timezone.utc),
        progress=True,
        reasoning=True,
        stopped=False,
        permissions={"view_reports", "manage_student_data"},
    )

    def require_parent(db, parent_id, student_id, permission):
        if parent_id != "parent" or student_id != "child" or permission not in state.permissions:
            raise SchoolError("ACCESS_DENIED")

    def require_student(db, student_id):
        if student_id != "child":
            raise SchoolError("ACCESS_DENIED")

    def resolve(db, student_id, assignment_id, scope_version=None):
        if (
            not state.active
            or student_id != scope.student_id
            or assignment_id != scope.assignment_id
            or scope_version not in (None, scope.scope_version)
        ):
            raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
        return scope

    def write(number, **kwargs):
        data = event(number, **kwargs).model_dump(
            exclude={"assessed_at", "rubric_version", "teaching"}
        )
        return mastery.record_evidence(db, **data)

    def practice(db, student_id, assignment_id):
        if state.stopped:
            raise SchoolError("LEARNING_TIME_EXHAUSTED")
        return state

    state.write = write
    monkeypatch.setattr(
        lessons, "summary", lambda db, sid, aid, version: (2, 6, clock[0].isoformat())
    )
    monkeypatch.setattr(database, "now", lambda: clock[0])
    monkeypatch.setattr(security, "require_parent", require_parent)
    monkeypatch.setattr(security, "require_student", require_student)
    monkeypatch.setattr(security, "settings", lambda db, student_id: state)
    monkeypatch.setattr(
        privacy,
        "cutoff",
        lambda db, student_id: max(clock[0] - timedelta(days=state.retention_days), state.floor),
    )
    monkeypatch.setattr(assignment_service, "resolve_scope", resolve)
    monkeypatch.setattr(
        assignment_service,
        "assigned_scopes",
        lambda db, sid: [scope] if state.active and sid == "child" else [],
    )
    monkeypatch.setattr(learning_time, "balance", lambda db, sid, aid: state)
    monkeypatch.setattr(learning_time, "require_practice", practice)
    return state


@pytest.fixture
def study_group(household, clock, monkeypatch):
    """Exercise signed users, guardian links, routes and SQLite using two approved scopes.

    Keep just the Epic 3 foreign keys in this fixture. Selection and time limits
    belong to the separately tested assignment service.
    """
    from types import SimpleNamespace

    from deeptutor.school_learning.application import assignment_service, lessons
    from deeptutor.school_learning.domain import learning_time
    from deeptutor.school_learning.errors import SchoolError
    from deeptutor.school_learning.storage import database

    scripts = dict(database.migrations())
    scripts[3] = """
        CREATE TABLE school_assignments(assignment_id TEXT PRIMARY KEY);
        CREATE TABLE school_assignment_objectives(objective_id TEXT PRIMARY KEY);
    """
    schema = tuple((n, scripts[n]) for n in (1, 3, 6, 8))
    monkeypatch.setattr(database, "migrations", lambda: schema)
    monkeypatch.setattr(database, "now", lambda: clock[0])
    h = household
    h.grant("alex")
    h.grant("kim")
    permissions = ["view_reports", "manage_student_data", "assign_materials"]

    def grant(name, permissions):
        assert (
            h.as_user("admin")
            .put(f"/admin/links/{h.ids['alex']}/{h.ids[name]}", json={"permissions": permissions})
            .is_success
        )

    scopes = {}
    for username, assignment, objective in (
        ("emma", "assignment", "halves"),
        ("lee", "other", "thirds"),
    ):
        grant(username, permissions)
        student = h.ids[username]
        scopes[student] = approved(student, assignment, objective)
        with database.transaction() as connection:
            connection.execute("INSERT INTO school_assignments VALUES (?)", (assignment,))
            connection.execute("INSERT INTO school_assignment_objectives VALUES (?)", (objective,))

    def resolve(db, student_id, assignment_id, scope_version=None):
        scope = scopes.get(student_id)
        if (
            scope is None
            or scope.assignment_id != assignment_id
            or scope_version not in (None, scope.scope_version)
        ):
            raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
        return scope

    def available(db, student_id, assignment_id):
        resolve(db, student_id, assignment_id)
        return SimpleNamespace(stopped=False)

    monkeypatch.setattr(assignment_service, "resolve_scope", resolve)
    monkeypatch.setattr(
        assignment_service,
        "assigned_scopes",
        lambda db, sid: [scopes[sid]] if sid in scopes else [],
    )
    monkeypatch.setattr(lessons, "summary", lambda db, sid, aid, version: (0, 6, None))
    monkeypatch.setattr(learning_time, "balance", available)
    monkeypatch.setattr(learning_time, "require_practice", available)
    return SimpleNamespace(h=h, scopes=scopes, grant=grant)
