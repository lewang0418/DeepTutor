"""Exercise, draft, submission and retention tests with real SQLite transactions."""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest

from deeptutor.school_learning.application import lessons
from deeptutor.school_learning.contracts.lessons import (
    LessonAnswer,
    LessonDraft,
    LessonStart,
    LessonSubmission,
)
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.lessons import retire
from tests.school_learning.integration.lesson_support import lesson_database  # noqa: F401


def _start(db):
    return lessons.start(db, "emma", "fractions", LessonStart())


def _answer(view, text, submission_id="first", **kwargs):
    return LessonSubmission(
        submission_id=submission_id,
        revision=view.draft.revision,
        response=LessonAnswer(answer=text, **kwargs),
    )


def _submit(db, view, text, **kwargs):
    return lessons.submit(db, "emma", view.exercise.exercise_id, _answer(view, text, **kwargs))


def test_repeated_start_and_ownership(lesson_db):
    with lesson_db.transaction() as db:
        first = _start(db)
        assert first == _start(db)
        assert first.completed == 0 and first.total == 6
        assert first.exercise.printed_page == 42
        assert first.exercise.page_id == "page42"
        assert not {"correct_answer", "key", "solution", "explanation"}.intersection(
            first.exercise.model_dump()
        )
        assert "EXCLUDED_OTHER_SKILL" not in first.model_dump_json()
        with pytest.raises(SchoolError):
            lessons.start(db, "emma", "fractions", LessonStart(objective_id="not-assigned"))
        with pytest.raises(SchoolError):
            lessons.view(db, "oliver", first.session_id)
        lesson_db.scope_version = 2
        with pytest.raises(SchoolError):
            lessons.view(db, "emma", first.session_id)
        second = _start(db)
        assert first.session_id != second.session_id
        lesson_db.enabled = False
        with pytest.raises(SchoolError):
            lessons.view(db, "emma", second.session_id)


def test_draft_survives_restart_but_refuses_a_late_write(lesson_db):
    with lesson_db.transaction() as db:
        view = _start(db)
        draft = LessonDraft(
            exercise_id=view.exercise.exercise_id,
            revision=0,
            response=LessonAnswer(
                answer="⅓", reasoning="oma selitys", strokes=[[(0.2, 0.3), (0.7, 0.8)]]
            ),
        )
        saved = lessons.save_draft(db, "emma", view.session_id, draft)
        assert saved.revision == 1
    with lesson_db.transaction() as db:
        resumed = _start(db)
        assert resumed.draft.response == draft.response
        changed = draft.model_copy(update={"response": LessonAnswer(answer="myöhässä")})
        with pytest.raises(SchoolError):
            lessons.save_draft(db, "emma", view.session_id, changed)
        assert lessons.view(db, "emma", view.session_id).draft == saved
        with pytest.raises(SchoolError):
            lessons.save_draft(db, "oliver", view.session_id, changed)
        with pytest.raises(SchoolError):
            _submit(db, view, "nimittäjä")


def test_optional_reasoning_is_transient(lesson_db):
    lesson_db.reasoning = False
    with lesson_db.transaction() as db:
        view = _start(db)
        assert not view.save_reasoning
        draft = LessonDraft(
            exercise_id=view.exercise.exercise_id,
            revision=0,
            response=LessonAnswer(
                answer="nimittäjä", reasoning="secret learner text", strokes=[[(0.1, 0.3)]]
            ),
        )
        saved = lessons.save_draft(db, "emma", view.session_id, draft)
        assert not saved.response.strokes and not saved.response.reasoning
        _submit(db, _start(db), "nimittäjä", reasoning="secret learner text")
        assert "secret learner text" not in "".join(db.iterdump())


def test_retry_concurrent_submission_and_rollback(lesson_db, monkeypatch):
    with lesson_db.transaction() as db:
        view = _start(db)

    def save():
        with lesson_db.transaction() as db:
            return _submit(db, view, "nimittäjä")

    def record(db, **event):
        lesson_db.events.append(event)
        return ["improvement"]

    monkeypatch.setattr(lessons, "record_evidence", record)
    with ThreadPoolExecutor(max_workers=2) as pool:
        a, b = list(pool.map(lambda _: save(), range(2)))
    assert a.attempt_id == b.attempt_id
    assert a.correct and b.correct and len(lesson_db.events) == 1
    assert sorted([a.events, b.events]) == [[], ["improvement"]]
    with lesson_db.transaction() as db:
        assert lessons.attempt(db, "emma", a.attempt_id).events == []
        with pytest.raises(SchoolError):
            lessons.attempt(db, "oliver", a.attempt_id)
        with pytest.raises(SchoolError):
            _submit(db, view, "osoittaja")
        with pytest.raises(SchoolError):
            _submit(db, view, "nimittäjä", submission_id="duplicate")
        current = lessons.advance(db, "emma", view.session_id, view.exercise.exercise_id)
    monkeypatch.setattr(
        lessons, "record_evidence", lambda db, **kw: (_ for _ in ()).throw(RuntimeError("failure"))
    )
    with pytest.raises(RuntimeError), lesson_db.transaction() as db:
        _submit(db, current, "3")
    with lesson_db.transaction() as db:
        assert _start(db).last_result is None


def test_translation_and_ambiguous_evidence(lesson_db, monkeypatch):
    def record(db, **event):
        lesson_db.events.append(event)
        return []

    monkeypatch.setattr(lessons, "record_evidence", record)
    with lesson_db.transaction() as db:
        first = _start(db)
        with pytest.raises(SchoolError):
            _submit(db, first, "")
        lessons.translate(db, "emma", first.exercise.exercise_id)
        lessons.translate(db, "emma", first.exercise.exercise_id)
        _submit(db, first, "nimittäjä")
        assert len(lesson_db.events) == 1
        event = lesson_db.events[0]
        assert event["translated"] and not event["helped"]
        second = lessons.advance(db, "emma", first.session_id, first.exercise.exercise_id)
        lesson_db.english = False
        assert not _start(db).exercise.english
        with pytest.raises(SchoolError):
            lessons.translate(db, "emma", second.exercise.exercise_id)
        _submit(db, second, "3")
        third = lessons.advance(db, "emma", first.session_id, second.exercise.exercise_id)
        assert third.exercise.question == "Kumpi on suurempi, ⅓ vai ¼? Perustele."
        with pytest.raises(SchoolError):
            _submit(db, third, "⅓")
        uncertain = _submit(db, third, "", strokes=[[(0.4, 0.2)]])
        assert uncertain.correct is None and uncertain.reasoning is None
        assert _start(db).completed == 2


def test_finish_resume_and_limit_keep_confirmed_results(lesson_db):
    with lesson_db.transaction() as db:
        first = _start(db)
        _submit(db, first, "nimittäjä")
        second = lessons.advance(db, "emma", first.session_id, first.exercise.exercise_id)
        _submit(db, second, "3")
        result = lessons.finish(db, "emma", first.session_id)
        assert result.status == "summary" and result.completed == 2
        assert result.exercise is None
        assert lessons.view(db, "emma", first.session_id) == result
        assert lessons.summary(db, "emma", "fractions", 1)[:2] == (2, 6)
        lesson_db.stopped = True
        for mode in ("strict", "flexible", "limited"):
            lesson_db.mode = mode
            lesson_db.can_continue = mode != "strict"
            stopped = lessons.view(db, "emma", first.session_id)
            assert stopped.status == "limit" and stopped.exercise is None and stopped.draft is None
            assert stopped.balance.can_continue == lesson_db.can_continue
            with pytest.raises(SchoolError):
                lessons.advance(db, "emma", first.session_id, second.exercise.exercise_id)
        lesson_db.stopped = False
        assert _start(db).completed == 2


def test_retention_and_cascade_clear_lesson(lesson_db):
    with lesson_db.transaction() as db:
        view = _start(db)
        _submit(db, view, "nimittäjä")
        retire(db, "emma", lesson_db.now - timedelta(days=1))
        assert _start(db).completed == 1
        retire(db, "emma", lesson_db.now + timedelta(days=1))
        retire(db, "emma", lesson_db.now + timedelta(days=1))
        with pytest.raises(SchoolError):
            lessons.view(db, "emma", view.session_id)
        _start(db)
        db.execute("DELETE FROM school_students WHERE student_id='emma'")
        assert not db.execute("SELECT * FROM school_lesson_sessions").fetchall()
        assert not db.execute("SELECT * FROM school_lesson_attempts").fetchall()


def test_reasoning_review_and_opt_out(lesson_db):
    from deeptutor.school_learning.lessons import clear_progress, clear_reasoning

    with lesson_db.transaction() as db:
        view = _start(db)
        result = _submit(
            db, view, "nimittäjä", reasoning="private explanation", strokes=[[(0.25, 0.5)]]
        )
        work = lessons.work(db, "emma", result.attempt_id)
        assert work.question == view.exercise.question
        assert work.answer.strokes == [[(0.25, 0.5)]]
        assert work.printed_page == 42
        with pytest.raises(SchoolError):
            lessons.work(db, "oliver", result.attempt_id)
        clear_reasoning(db, "emma")
        assert "private explanation" not in "".join(db.iterdump())
        assert not lessons.work(db, "emma", result.attempt_id).answer.strokes
        assert _start(db).draft.response == LessonAnswer(answer="nimittäjä")
        next_view = lessons.advance(db, "emma", view.session_id, view.exercise.exercise_id)
        lesson_db.progress = False
        clear_progress(db, "emma")
        with pytest.raises(SchoolError):
            lessons.work(db, "emma", result.attempt_id)
        assert _start(db).completed == 1
        assert lessons.summary(db, "emma", "fractions", 1) == (0, 6, None)
        assert _start(db).exercise == next_view.exercise


def test_retention_preserves_fresh_drafts(lesson_db):
    with lesson_db.transaction() as db:
        view = _start(db)
        initial = _submit(db, view, "nimittäjä", reasoning="old reasoning")
        lesson_db.now += timedelta(days=10)
        pending = lessons.advance(db, "emma", view.session_id, view.exercise.exercise_id)
        draft = LessonDraft(
            exercise_id=pending.exercise.exercise_id, revision=0, response=LessonAnswer(answer="3")
        )
        saved = lessons.save_draft(db, "emma", view.session_id, draft)
        retire(db, "emma", lesson_db.now - timedelta(days=1))
        assert _start(db).draft == saved
        assert _start(db).completed == 1
        assert "old reasoning" not in "".join(db.iterdump())
        with pytest.raises(SchoolError):
            lessons.work(db, "emma", initial.attempt_id)


def test_six_confirmed_results_and_no_double_start_on_completion(lesson_db, monkeypatch):
    def record(db, **event):
        lesson_db.events.append(event)
        return []

    monkeypatch.setattr(lessons, "record_evidence", record)
    with lesson_db.transaction() as db:
        item = _start(db)
        for index in range(6):
            problem = lessons.activity(db, "emma", item.exercise.exercise_id).problem
            reason = (
                (
                    "Leivät voivat olla erikokoisia."
                    if problem.template == "loaves"
                    else "Kun sama kokonainen jaetaan useampaan yhtä suureen osaan, palat pienenevät."
                )
                if problem.reason_required
                else ""
            )
            result = _submit(db, item, problem.key, reasoning=reason)
            assert result.correct is True
            if problem.reason_required:
                assert result.reasoning is True
            assert _start(db).completed == index + 1
            if index < 5:
                item = lessons.advance(db, "emma", item.session_id, item.exercise.exercise_id)
        finished = lessons.finish(db, "emma", item.session_id)
        assert finished.status == "completed"
        assert finished == _start(db)
        assert len({e["problem_id"] for e in lesson_db.events}) == 6
        assert [e["kind"] for e in lesson_db.events] == [
            "recall",
            "recall",
            "explain",
            "familiar",
            "error_puzzle",
            "unfamiliar",
        ]
        assert lessons.statuses(db, "emma", "fractions")[0].status == "completed"


def test_current_objective_and_source_revision_required_on_every_page(lesson_db, monkeypatch):
    from deeptutor.school_learning.application import assignment_service

    original = assignment_service.resolve_scope
    revision = [9]

    def scope(*args):
        data = original(*args)
        data.objectives.append(data.objectives[0].model_copy(update={"objective_id": "secondary"}))
        data.sources.append(
            data.sources[0].model_copy(
                update={"printed": 50, "page_id": "photo", "revision": revision[0]}
            )
        )
        return data

    monkeypatch.setattr(assignment_service, "resolve_scope", scope)
    with lesson_db.transaction() as db:
        view = _start(db)
        assert view.exercise.printed_page == 42
        _submit(db, view, "nimittäjä")
        other = lessons.advance(db, "emma", view.session_id, view.exercise.exercise_id)
        assert other.exercise.printed_page == 50
        assert other.exercise.page_id == "photo"
        assert lessons.summary(db, "emma", "fractions", 1)[:2] == (1, 12)
        assert lessons.summary(db, "emma", "fractions", 1, "skill")[:2] == (1, 6)
        revision[0] += 1
        with pytest.raises(SchoolError, match="ASSIGNMENT_SCOPE_CHANGED"):
            _start(db)


def test_saved_result_does_not_accept_late_edits_or_replay_rewards(lesson_db, monkeypatch):
    monkeypatch.setattr(lessons, "record_evidence", lambda *a, **kw: ["improvement"])
    with lesson_db.transaction() as db:
        item = _start(db)
        outcome = _submit(db, item, "nimittäjä")
        assert outcome.events == ["improvement"]
        assert _start(db).last_result.events == []
        changed = LessonDraft(
            exercise_id=item.exercise.exercise_id,
            revision=outcome.revision,
            response=LessonAnswer(answer="osoittaja"),
        )
        with pytest.raises(SchoolError, match="SUBMISSION_CONFLICT"):
            lessons.save_draft(db, "emma", item.session_id, changed)
        assert _start(db).draft.response.answer == "nimittäjä"


def test_same_page_excerpts_expire_and_cannot_reopen_after_maintenance_delay(
    lesson_db, monkeypatch
):
    from deeptutor.school_learning.application import assignment_service

    original = assignment_service.resolve_scope

    def scoped(*args):
        data = original(*args)
        data.sources.insert(1, data.sources[0].model_copy(update={"text": "Toinen valittu kohta"}))
        return data

    monkeypatch.setattr(assignment_service, "resolve_scope", scoped)
    with lesson_db.transaction() as db:
        first = _start(db)
        _submit(db, first, "nimittäjä")
        other = lessons.advance(db, "emma", first.session_id, first.exercise.exercise_id)
        assert (
            lessons.activity(db, "emma", other.exercise.exercise_id).source.text
            == "Toinen valittu kohta"
        )
    lesson_db.now += timedelta(days=90)
    with lesson_db.transaction(write=False) as db:
        db.execute("PRAGMA query_only = ON")
        with pytest.raises(SchoolError, match="RESOURCE_NOT_FOUND"):
            lessons.view(db, "emma", first.session_id)
    with lesson_db.transaction() as db:
        fresh = _start(db)
        assert fresh.session_id != first.session_id and not fresh.results
