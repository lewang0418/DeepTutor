"""Selection completeness, exact section boundaries and deterministic school goals."""

import sqlite3

from pydantic import ValidationError
import pytest

from deeptutor.school_learning.contracts.assignments import AssignmentPlan, AssignmentSelection
from deeptutor.school_learning.domain.assignment_scope import select_material, validate_plan
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage import database
from tests.school_learning.assignment_fixtures import OTHER, material, plan, top


@pytest.fixture
def book(family, monkeypatch):
    return material(family, monkeypatch)


@pytest.mark.parametrize(
    "selection,count,regions",
    [
        ({"whole": True}, 8, 16),
        ({"chapters": ["Luku 3"]}, 4, 8),
        ({"ranges": [{"start": 42, "end": 49}], "pages": [45, 45]}, 8, 16),
        ({"ranges": [{"start": 42, "end": 43}], "pages": [49]}, 3, 6),
    ],
)
def test_select_complete_scope_without_duplicate_pages(book, selection, count, regions):
    result = select_material(book, AssignmentSelection.model_validate(selection))
    assert not result.issues and len(result.references()) == count
    assert len(result.keys) == regions
    assert all(ref.printed in range(42, 50) for ref in result.references())


def test_section_only_even_with_adjacent_source(book):
    ref = top(book.pages[0])
    result = select_material(book, AssignmentSelection(regions=[ref, ref]))
    assert len(result.keys) == 1 and result.references()[0].sections == ["Vertailu"]
    assert result.concepts() == {"unit_comparison"}
    changed = select_material(book, AssignmentSelection(regions=[ref | {"revision": 1}]))
    assert changed.issues[0].code == "source_changed"
    wrong = select_material(book, AssignmentSelection(regions=[ref | {"index": 8}]))
    assert wrong.issues


def test_prevents_silent_shrinking(family, monkeypatch):
    book = material(family, monkeypatch, pending=45)
    result = select_material(book, AssignmentSelection.model_validate(plan(42, 50)["selection"]))
    assert {(i.code, i.printed) for i in result.issues} == {("pending", 45), ("missing", 50)}
    assert select_material(book, AssignmentSelection()).issues[0].code == "empty"
    with pytest.raises(ValidationError):
        AssignmentSelection(ranges=[{"start": 49, "end": 42}])
    with pytest.raises(ValidationError):
        AssignmentSelection(pages=[0])


def test_plan_requires_current_concept_goal_and_valid_date(book):
    raw = plan()
    raw["selection"] = {"regions": [top(book.pages[0])]}
    chosen = select_material(book, AssignmentSelection.model_validate(raw["selection"]))
    assert not validate_plan(AssignmentPlan.model_validate(raw), chosen, True)
    assert {
        issue.field for issue in validate_plan(AssignmentPlan.model_validate(raw), chosen, False)
    } == {"english"}
    for change in (
        {"deadline": "2026-02-29"},
        {"deadline": 0},
        {"deadline": "2027-01-08T00:00:00Z"},
        {"target": 6},
        {"target": 0},
    ):
        with pytest.raises(ValidationError):
            AssignmentPlan.model_validate(raw | change)
    assert {
        i.field for i in validate_plan(AssignmentPlan(selection=chosen.selection), chosen, True)
    } == {"deadline", "target", "goals", "policy"}
    for goal in [
        {"concept": "equivalence", "goal": OTHER},
        {"concept": "unit_comparison", "goal": "Maantiede"},
    ]:
        assert (
            validate_plan(AssignmentPlan.model_validate(raw | {"goals": [goal]}), chosen, True)[
                0
            ].field
            == "goals"
        )


def test_upgrade_v2_material_and_restore(tmp_path, monkeypatch):
    scripts = database.migrations()[:3]
    assert [version for version, _ in scripts] == [1, 2, 3]
    original = sqlite3.connect(tmp_path / "original.sqlite3")
    scratch = sqlite3.connect(tmp_path / "copy.sqlite3")
    try:
        monkeypatch.setattr(database, "migrations", lambda: scripts[:2])
        database.migrate(original)
        original.execute("INSERT INTO school_students(student_id) VALUES('emma')")
        original.execute("""INSERT INTO school_books(book_id,student_id,title,edition,grade,subject,created_at)
          VALUES('b','emma','Matematiikka 4','Syksy',4,'mathematics','2026-10-12')""")
        original.commit()
        original.backup(scratch)
        monkeypatch.setattr(database, "migrations", lambda: scripts)
        with pytest.raises(SchoolError) as err:
            database.migrate(scratch)
        assert err.value.code == "SCHOOL_UPGRADE_REQUIRED"
        database.migrate(scratch, verified_upgrade=True)
        assert scratch.execute("PRAGMA user_version").fetchone()[0] == 3
        assert scratch.execute("SELECT COUNT(*) FROM school_assignments").fetchone()[0] == 0
        assert scratch.execute("SELECT student_id FROM school_books").fetchone()[0] == "emma"
        assert not scratch.execute("PRAGMA foreign_key_check").fetchall()
        assert scratch.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        original.backup(scratch)
        assert scratch.execute("PRAGMA user_version").fetchone()[0] == 2
        assert not scratch.execute(
            "SELECT 1 FROM sqlite_master WHERE name='school_assignments'"
        ).fetchone()
        assert scratch.execute("SELECT title FROM school_books").fetchone()[0] == "Matematiikka 4"
    finally:
        original.close()
        scratch.close()
