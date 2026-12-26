"""School progress and local pilot reconciliation."""

from fastapi import APIRouter, Depends

from deeptutor.school_learning.application import mastery
from deeptutor.school_learning.contracts.mastery import (
    SchoolEvaluation,
    SchoolObservationRequest,
    SchoolProgress,
    SchoolReviewQueue,
    SchoolTeachingMatch,
)
from deeptutor.school_learning.storage import database

from .dependencies import SchoolRoute, learner_id, parent_id

router = APIRouter(route_class=SchoolRoute)


@router.get("/students/{student_id}/evaluation")
def evaluation(student_id: str, current: str = Depends(parent_id)) -> SchoolEvaluation:
    with database.transaction(write=False) as db:
        return mastery.evaluation(db, current, student_id)


@router.put("/students/{student_id}/evaluation/assignments/{assignment_id}")
def observe_session(
    student_id: str,
    assignment_id: str,
    body: SchoolObservationRequest,
    current: str = Depends(parent_id),
) -> SchoolEvaluation:
    with database.transaction() as db:
        mastery.observe(db, current, student_id, assignment_id, enabled=body.enabled)
        return mastery.evaluation(db, current, student_id)


@router.put("/students/{student_id}/evaluation")
def match_prior_teaching(
    student_id: str, body: SchoolTeachingMatch, current: str = Depends(parent_id)
) -> SchoolEvaluation:
    with database.transaction() as db:
        mastery.match(db, current, student_id, body)
        return mastery.evaluation(db, current, student_id)


@router.get("/me/progress")
def progress(current: str = Depends(learner_id)) -> SchoolProgress:
    with database.transaction(write=False) as db:
        return mastery.progress(db, current)


@router.get("/me/reviews")
def review_queue(current: str = Depends(learner_id)) -> SchoolReviewQueue:
    with database.transaction(write=False) as db:
        return mastery.queue(db, current)
