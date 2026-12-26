"""One real lesson transaction for adaptation, corrections and evidence projection."""

from contextlib import closing
from datetime import timedelta
import sqlite3

import pytest

from deeptutor.school_learning.application import lessons
from deeptutor.school_learning.contracts.lessons import (
    LessonAnswer,
    LessonStart,
    LessonSubmission,
    StripModel,
)
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.lessons import clear_progress, clear_reasoning, retire
from deeptutor.school_learning.storage import database
from tests.school_learning.integration.lesson_support import lesson_database  # noqa:F401

WORDS = "Kun sama kokonainen jaetaan useampaan yhtä suureen osaan, palat pienenevät."


def _start(db, kind="normal"):
    return lessons.start(db, "emma", "fractions", LessonStart(kind=kind))


def _go(db, view):
    return lessons.advance(db, "emma", view.session_id, view.exercise.exercise_id)


def _problem(db, view):
    return lessons.activity(db, "emma", view.exercise.exercise_id).problem


def _send(db, view, text, reason="", *, correction=None, model=None, submission="attempt"):
    return lessons.submit(
        db,
        "emma",
        view.exercise.exercise_id,
        LessonSubmission(
            submission_id=submission,
            revision=view.draft.revision,
            correction_of=correction,
            response=LessonAnswer(answer=text, reasoning=reason, model=model),
        ),
    )


def _comparison(db):
    view = _start(db)
    _send(db, view, "nimittäjä")
    view = _go(db, view)
    _send(db, view, "3")
    view = _go(db, view)
    assert view.exercise.question == "Kumpi on suurempi, ⅓ vai ¼? Perustele."
    return view


def _help(db, view):
    db.execute(
        "UPDATE school_exercises SET helped=1 WHERE exercise_id=?", (view.exercise.exercise_id,)
    )


def _capture(monkeypatch, lesson_db):
    def record(db, **values):
        lesson_db.events.append(values)
        return ["correction"] if values["correction_of"] else []

    monkeypatch.setattr(lessons, "record_evidence", record)


@pytest.mark.parametrize(
    "reason,confirmed",
    [
        ("", False),
        ("Neljä on suurempi kuin kolme.", True),
        ("Koska 4 on suurempi kuin 3.", True),
        ("Neljäsosa on suurempi kuin kolmasosa, koska neljä on suurempi kuin kolme.", True),
        ("A quarter is larger because four is larger than three.", True),
        ("Neljä ei ole suurempi kuin kolme.", False),
        ("Neljä on suurempi kuin kolme, mutta osat ovat pienempiä.", False),
        ("Koska 5 on suurempi kuin 3.", False),
        ("Arvasin.", False),
    ],
)
def test_misconception_needs_matching_answer_and_clear_reason(
    lesson_db, monkeypatch, reason, confirmed
):
    _capture(monkeypatch, lesson_db)
    with lesson_db.transaction() as db:
        item = _comparison(db)
        result = _send(db, item, "¼", reason)
        assert not result.correct
        event = lesson_db.events[-1]
        assert (event["misconception"] == "larger_denominator") is confirmed
        if confirmed:
            assert result.reasoning is False
            assert "nimittäj" in result.feedback and "samankokois" in result.feedback
        else:
            assert result.reasoning is None and "Miten" in result.feedback
        assert "⅓" not in result.feedback


@pytest.mark.parametrize("setting", ["reasoning", "progress"])
def test_disabled_category_never_stores_a_diagnosis(lesson_db, monkeypatch, setting):
    _capture(monkeypatch, lesson_db)
    setattr(lesson_db, setting, False)
    with lesson_db.transaction() as db:
        item = _comparison(db)
        result = _send(db, item, "¼", "Koska 4 on suurempi kuin 3.")
        assert "Miten" in result.feedback
        assert not lesson_db.events or lesson_db.events[-1]["misconception"] is None
        assert "larger_denominator" not in "".join(db.iterdump())
        if setting == "reasoning":
            assert "Koska 4" not in "".join(db.iterdump())


def test_opt_out_clears_diagnostic_feedback_as_well_as_reasoning(lesson_db):
    with lesson_db.transaction() as db:
        item = _comparison(db)
        first = _send(db, item, "¼", "Koska 4 on suurempi kuin 3.")
        assert "nimittäj" in first.feedback
        clear_reasoning(db, "emma")
        retrieved = lessons.work(db, "emma", first.attempt_id)
        assert "Miten" in retrieved.outcome.feedback and not retrieved.answer.reasoning
        assert retrieved.outcome.reasoning is None


def test_correction_links_to_first_and_cannot_create_new_independent_credit(lesson_db, monkeypatch):
    _capture(monkeypatch, lesson_db)
    with lesson_db.transaction() as db:
        item = _comparison(db)
        first = _send(db, item, "¼")
        item = _start(db)
        with pytest.raises(SchoolError, match="SUBMISSION_CONFLICT"):
            _send(db, item, "⅓", WORDS, submission="other")
        clarified = _send(db, item, "¼", "4 > 3", correction=first.attempt_id, submission="reason")
        assert "nimittäj" in clarified.feedback
        assert lesson_db.events[-1]["misconception"] is None
        item = _start(db)
        unsupported = _send(
            db, item, "⅓", "En tiedä.", correction=first.attempt_id, submission="unsure"
        )
        assert unsupported.correct is None and not unsupported.reasoning
        assert "⅓" not in unsupported.feedback
        item = _start(db)
        picture = StripModel(
            left_parts=3, right_parts=4, left_shaded=1, right_shaded=1, wholes="equal"
        )

        def correction():
            return _send(
                db, item, "⅓", model=picture, correction=first.attempt_id, submission="fix"
            )

        corrected = correction()
        assert corrected.correct and corrected.reasoning and corrected.events
        assert "Korjasit" in corrected.feedback and "⅓" in corrected.feedback
        assert corrected.correction_of == first.attempt_id and corrected.next_step == "fresh"
        duplicate = correction()
        assert duplicate.attempt_id == corrected.attempt_id and not duplicate.events
        with pytest.raises(SchoolError, match="SUBMISSION_CONFLICT"):
            _send(db, item, "¼", correction=first.attempt_id, submission="fix")
        assert lessons.work(db, "emma", first.attempt_id).answer.answer == "¼"
        assert lessons.work(db, "emma", corrected.attempt_id).answer.model == picture
        assert len(lesson_db.events) == 6
        assert all(e["correction_of"] == first.attempt_id for e in lesson_db.events[-3:])
        assert _start(db).completed == 3


def test_supported_success_is_followed_by_one_new_unassisted_item(lesson_db):
    with lesson_db.transaction() as db:
        item = _comparison(db)
        _help(db, item)
        assisted = _send(db, item, "⅓", WORDS)
        assert assisted.assisted and assisted.next_step == "fresh"
        assert _send(db, item, "⅓", WORDS) == assisted
        assert assisted.total == 7 and _start(db).total == 7
        original = _problem(db, item)
        lesson_db.stopped = True
        with pytest.raises(SchoolError, match="LEARNING_TIME_EXHAUSTED"):
            _go(db, item)
        assert lessons.finish(db, "emma", item.session_id).status == "limit"
        lesson_db.stopped = False
        fresh = _go(db, _start(db))
        assert not fresh.help_turn and fresh.exercise.english
        problem = _problem(db, fresh)
        assert problem.problem_id != original.problem_id
        assert {problem.left, problem.right} != {original.left, original.right}
        assert problem.kind == original.kind
        assert fresh.objective_id == item.objective_id and _start(db) == fresh
        assert fresh.draft.revision == 0 and not fresh.draft.response.answer
        assert not _send(db, fresh, problem.key, WORDS).assisted


def test_unavailable_variation_does_not_move_or_record_an_error(lesson_db, monkeypatch):
    with lesson_db.transaction() as db:
        item = _comparison(db)
        _help(db, item)
        result = _send(db, item, "⅓", WORDS)
        monkeypatch.setattr(lessons, "candidates", lambda *a: iter(()))
        with pytest.raises(SchoolError, match="PRACTICE_VARIANT_UNAVAILABLE"):
            _go(db, item)
        assert _start(db).last_result == result and _start(db).completed == 3


@pytest.mark.parametrize("progress", [True, False])
@pytest.mark.parametrize("concept", ["unit_comparison", "equivalence"])
def test_two_errors_then_supported_then_independent_return(lesson_db, progress, concept):
    lesson_db.progress = progress
    lesson_db.concept = concept
    with lesson_db.transaction() as db:
        item = _start(db)
        _send(db, item, "osoittaja")
        _send(db, item, "osoittaja")
        second = _go(db, item)
        assert not second.exercise.simpler
        lessons.translate(db, "emma", second.exercise.exercise_id)
        miss = _send(db, second, "8")
        assert miss.next_step == "simpler" and miss.translated and not miss.assisted
        small = _go(db, second)
        assert small.exercise.simpler and not small.help_turn
        first = _problem(db, small)
        assert max(first.left, first.right) <= 6 and first.template == "strips"
        _help(db, small)
        assisted = _send(db, small, first.key)
        assert assisted.assisted and assisted.next_step == "simpler"
        again = _go(db, small)
        new = _problem(db, again)
        assert new.problem_id != first.problem_id and again.exercise.simpler and not again.help_turn
        lessons.translate(db, "emma", again.exercise.exercise_id)
        independent = _send(db, again, new.key)
        assert (
            independent.translated
            and not independent.assisted
            and independent.next_step == "return"
        )
        original = _go(db, again)
        assert not original.exercise.simpler and original.objective_id == small.objective_id
        assert _problem(db, original).problem_id not in {first.problem_id, new.problem_id}
        assert _start(db) == original
        if not progress:
            assert not db.execute("SELECT * FROM school_lesson_attempts").fetchall()


def test_independent_success_resets_sequence_even_in_english(lesson_db):
    with lesson_db.transaction() as db:
        item = _start(db)
        _send(db, item, "osoittaja")
        second = _go(db, item)
        lessons.translate(db, "emma", second.exercise.exercise_id)
        _send(db, second, "3")
        third = _go(db, second)
        assert _send(db, third, "¼").next_step is None
        assert not _go(db, third).exercise.simpler


def test_helper_and_corrections_never_count_as_second_error(lesson_db):
    with lesson_db.transaction() as db:
        item = _start(db)
        first = _send(db, item, "osoittaja")
        _send(db, _start(db), "osoittaja", correction=first.attempt_id, submission="retry")
        next_item = _go(db, item)
        assert not next_item.exercise.simpler
        _help(db, next_item)
        assert not _send(db, next_item, "4").next_step
        third = _go(db, next_item)
        assert not third.exercise.simpler
        assert _send(db, third, "¼").next_step == "simpler"


def test_recommended_practice_can_continue_the_same_objective_only(lesson_db, monkeypatch):
    monkeypatch.setattr(lessons, "require_review", lambda *a: "explain")
    with lesson_db.transaction() as db:
        first = _start(db, "practice")
        problem = _problem(db, first)
        _send(db, first, f"1/{max(problem.left, problem.right)}")
        assert lessons.finish(db, "emma", first.session_id).status == "completed"
        second = _start(db, "practice")
        p = _problem(db, second)
        assert p.problem_id != problem.problem_id
        assert _send(db, second, f"1/{max(p.left, p.right)}").next_step == "simpler"
        assert _go(db, second).exercise.simpler
        lesson_db.scope_version += 1
        other = _start(db, "practice")
        assert not other.exercise.simpler
        assert not _send(db, other, "¼").next_step
        clear_progress(db, "emma")
        retire(db, "emma", lesson_db.now + timedelta(days=1))
        assert not db.execute("SELECT * FROM school_lesson_guidance").fetchall()


def test_v5_upgrade_rolls_back_as_one_school_transaction(tmp_path, monkeypatch):
    migrations = database.migrations()
    old = tuple((n, sql) for n, sql in migrations if n <= 4)
    latest = dict(migrations)[5]
    with closing(sqlite3.connect(tmp_path / "guidance.sqlite", isolation_level=None)) as db:
        db.execute("PRAGMA foreign_keys=ON")
        monkeypatch.setattr(database, "migrations", lambda: old)
        database.migrate(db)
        db.execute("INSERT INTO school_students(student_id) VALUES('emma')")
        monkeypatch.setattr(database, "migrations", lambda: (*old, (5, latest + "\nINVALID;")))
        with pytest.raises(sqlite3.OperationalError):
            database.migrate(db, verified_upgrade=True)
        assert db.execute("PRAGMA user_version").fetchone()[0] == 4
        assert not db.execute(
            "SELECT 1 FROM sqlite_master WHERE name='school_lesson_guidance'"
        ).fetchall()
        monkeypatch.setattr(database, "migrations", lambda: (*old, (5, latest)))
        database.migrate(db, verified_upgrade=True)
        assert db.execute("PRAGMA user_version").fetchone()[0] == 5
        assert db.execute("SELECT student_id FROM school_students").fetchone()[0] == "emma"
        assert not db.execute("PRAGMA foreign_key_check").fetchall()


def test_cutoff_blocks_revival_on_read_write_and_resume(lesson_db):
    from deeptutor.school_learning.contracts.lessons import LessonDraft

    with lesson_db.transaction() as db:
        item = _comparison(db)
        draft = lessons.save_draft(
            db,
            "emma",
            item.session_id,
            LessonDraft(
                exercise_id=item.exercise.exercise_id,
                revision=0,
                response=LessonAnswer(answer="¼", reasoning="private"),
            ),
        )
        before = item.results[0].attempt_id
    lesson_db.now += timedelta(days=90)
    with lesson_db.transaction(write=False) as db:
        db.execute("PRAGMA query_only = ON")
        assert lessons.summary(db, "emma", "fractions", 1) == (0, 6, None)
        for read in (
            lambda: lessons.view(db, "emma", item.session_id),
            lambda: lessons.work(db, "emma", before),
            lambda: lessons.attempt(db, "emma", before),
            lambda: lessons.activity(db, "emma", draft.exercise_id, active=False),
        ):
            with pytest.raises(SchoolError, match="RESOURCE_NOT_FOUND"):
                read()
    with lesson_db.transaction() as db:
        with pytest.raises(SchoolError, match="RESOURCE_NOT_FOUND"):
            lessons.save_draft(db, "emma", item.session_id, draft)
        fresh = _start(db)
        assert fresh.session_id != item.session_id and not fresh.results
        assert "private" not in "".join(db.iterdump())


def test_older_first_attempt_cannot_become_independent_after_expiry(lesson_db, monkeypatch):
    from deeptutor.school_learning.contracts.lessons import LessonDraft

    _capture(monkeypatch, lesson_db)
    with lesson_db.transaction() as db:
        item = _comparison(db)
        original = _send(db, item, "¼")
        lesson_db.now += timedelta(days=1)
        lessons.save_draft(
            db,
            "emma",
            item.session_id,
            LessonDraft(
                exercise_id=item.exercise.exercise_id,
                revision=1,
                response=LessonAnswer(answer="⅓", reasoning=WORDS),
            ),
        )
        lesson_db.now += timedelta(days=89)
        view = _start(db)
        assert view.exercise.first_attempt_id == original.attempt_id and not view.results
        with pytest.raises(SchoolError, match="SUBMISSION_CONFLICT"):
            _send(db, view, "⅓", WORDS, submission="bad")
        correction = _send(db, view, "⅓", WORDS, submission="good", correction=original.attempt_id)
        assert correction.correction_of == original.attempt_id and correction.reasoning


def test_same_page_regions_use_the_exact_excerpt_selected_for_this_position(lesson_db, monkeypatch):
    from deeptutor.school_learning.application import assignment_service

    original = assignment_service.resolve_scope

    def scope(*args):
        data = original(*args)
        data.sources.insert(1, data.sources[0].model_copy(update={"text": "TOINEN ALUE"}))
        return data

    monkeypatch.setattr(assignment_service, "resolve_scope", scope)
    with lesson_db.transaction() as db:
        item = _start(db)
        selected = lessons.next_source(lessons.activity(db, "emma", item.exercise.exercise_id))
        assert selected.text == "TOINEN ALUE"
        _send(db, item, "nimittäjä")
        other = _go(db, item)
        assert lessons.activity(db, "emma", other.exercise.exercise_id).source == selected


def test_practice_never_uses_an_expired_error(lesson_db, monkeypatch):
    monkeypatch.setattr(lessons, "require_review", lambda *a: "explain")
    with lesson_db.transaction() as db:
        item = _start(db, "practice")
        result = _send(db, item, "¼")
        lesson_db.now += timedelta(days=1)
        item = _start(db, "practice")
        _send(db, item, "¼", correction=result.attempt_id, submission="again")
        lessons.finish(db, "emma", item.session_id)
        lesson_db.now += timedelta(days=89)
        recent = _start(db, "practice")
        p = _problem(db, recent)
        assert _send(db, recent, f"1/{max(p.left, p.right)}").next_step is None


def test_error_puzzle_solution_distinguishes_an_unresolved_drawing_and_checked_correction(
    lesson_db,
):
    with lesson_db.transaction() as db:
        item = _comparison(db)
        _send(db, item, "⅓", WORDS)
        item = _go(db, item)
        _send(db, item, _problem(db, item).key)
        item = _go(db, item)
        assert item.exercise.puzzle and item.exercise.question.startswith("Etsi virhe!")
        original = _send(db, item, "¼")
        item = _start(db)
        picture = lessons.submit(
            db,
            "emma",
            item.exercise.exercise_id,
            LessonSubmission(
                submission_id="ambiguous",
                revision=item.draft.revision,
                correction_of=original.attempt_id,
                response=LessonAnswer(answer="⅓", strokes=[[(0.0, 0.0), (0.1, 0.2)]]),
            ),
        )
        assert picture.correct is None and not picture.reasoning
        assert "⅓" not in picture.feedback
        fixed = _send(
            db, _start(db), "⅓", WORDS, correction=original.attempt_id, submission="fixed"
        )
        assert "Korjasit" in fixed.feedback and "⅓ on suurempi kuin ¼" in fixed.feedback
        assert fixed.next_step == "fresh"
        saved = lessons.work(db, "emma", fixed.attempt_id)
        assert saved.printed_page == 42
        assert saved.answer.reasoning == WORDS
        assert saved.outcome.correction_of == original.attempt_id


def test_recommended_practice_reopens_the_pending_adjustment_without_an_extra_opportunity(
    lesson_db, monkeypatch
):
    monkeypatch.setattr(lessons, "require_review", lambda *a: "explain")
    with lesson_db.transaction() as db:
        item = _start(db)
        _send(db, item, "osoittaja")
        second = _go(db, item)
        _send(db, second, "8")
        lessons.finish(db, "emma", item.session_id)
        pending = _start(db, "practice")
        assert pending.session_id == item.session_id and pending.last_result.next_step == "simpler"
        small = _go(db, pending)
        assert small.exercise.simpler and _start(db, "practice") == small
        assert db.execute("SELECT COUNT(*) FROM school_lesson_sessions").fetchone()[0] == 1
        lesson_db.progress = False
        with pytest.raises(SchoolError, match="PROGRESS_DISABLED"):
            _start(db, "practice")
        assert _start(db).exercise.exercise_id == small.exercise.exercise_id


def test_pending_observation_sheet_cannot_drive_an_independent_transition(lesson_db):
    lesson_db.observed = True
    with lesson_db.transaction() as db:
        first = _start(db)
        _send(db, first, "osoittaja")
        second = _go(db, first)
        assert _send(db, second, "4").next_step is None
        assert not _go(db, second).exercise.simpler
