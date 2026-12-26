"""Authenticated, non-cacheable learner session endpoints."""

from fastapi import APIRouter, Depends

from deeptutor.school_learning.application import lessons
from deeptutor.school_learning.contracts.lessons import (
    AttemptWork,
    LessonAdvance,
    LessonDraft,
    LessonOutcome,
    LessonStart,
    LessonStatus,
    LessonSubmission,
    LessonTask,
    LessonView,
)
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage import database

from .dependencies import SchoolRoute, learner_id

router = APIRouter(route_class=SchoolRoute)


@router.get("/assignments/{assignment_id}/sessions")
def list_lesson_statuses(
    assignment_id: str, current: str = Depends(learner_id)
) -> list[LessonStatus]:
    with database.transaction() as db:
        return lessons.statuses(db, current, assignment_id)


@router.post("/assignments/{assignment_id}/sessions")
def start_lesson(
    assignment_id: str, request: LessonStart, current: str = Depends(learner_id)
) -> LessonView:
    with database.transaction() as db:
        return lessons.start(db, current, assignment_id, request)


@router.get("/sessions/{session_id}")
def get_lesson(session_id: str, current: str = Depends(learner_id)) -> LessonView:
    with database.transaction() as db:
        return lessons.view(db, current, session_id)


@router.get("/sessions/{session_id}/exercise")
def get_exercise(session_id: str, current: str = Depends(learner_id)) -> LessonTask:
    with database.transaction() as db:
        exercise = lessons.view(db, current, session_id).exercise
        if not exercise:
            raise SchoolError("EXERCISE_UNAVAILABLE")
        return exercise


@router.put("/sessions/{session_id}/draft")
def save_lesson_draft(
    session_id: str, request: LessonDraft, current: str = Depends(learner_id)
) -> LessonDraft:
    with database.transaction() as db:
        return lessons.save_draft(db, current, session_id, request)


@router.post("/sessions/{session_id}/advance")
def advance_lesson(
    session_id: str, request: LessonAdvance, current: str = Depends(learner_id)
) -> LessonView:
    with database.transaction() as db:
        return lessons.advance(db, current, session_id, request.exercise_id)


@router.post("/sessions/{session_id}/resume")
def resume_lesson(session_id: str, current: str = Depends(learner_id)) -> LessonView:
    with database.transaction() as db:
        return lessons.resume(db, current, session_id)


@router.post("/sessions/{session_id}/complete")
def finish_lesson(session_id: str, current: str = Depends(learner_id)) -> LessonView:
    with database.transaction() as db:
        return lessons.finish(db, current, session_id)


@router.post("/exercises/{exercise_id}/translation")
def translate_exercise(exercise_id: str, current: str = Depends(learner_id)) -> LessonTask:
    with database.transaction() as db:
        return lessons.translate(db, current, exercise_id)


@router.post("/exercises/{exercise_id}/attempts")
def check_lesson_answer(
    exercise_id: str, request: LessonSubmission, current: str = Depends(learner_id)
) -> LessonOutcome:
    with database.transaction() as db:
        return lessons.submit(db, current, exercise_id, request)


@router.get("/attempts/{attempt_id}")
def get_attempt(attempt_id: str, current: str = Depends(learner_id)) -> LessonOutcome:
    with database.transaction() as db:
        return lessons.attempt(db, current, attempt_id)


@router.get("/attempts/{attempt_id}/work")
def review_work(attempt_id: str, current: str = Depends(learner_id)) -> AttemptWork:
    with database.transaction() as db:
        return lessons.work(db, current, attempt_id)
