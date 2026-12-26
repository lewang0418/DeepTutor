"""Earned achievements are private, read-only and bound to the authenticated student."""

from fastapi import APIRouter, Depends, Request

from deeptutor.school_learning.application import rewards
from deeptutor.school_learning.contracts.rewards import SchoolAchievements
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.storage import database

from .dependencies import SchoolRoute, learner_id

router = APIRouter(route_class=SchoolRoute)


@router.get("/me/achievements")
def achievements(request: Request, current: str = Depends(learner_id)) -> SchoolAchievements:
    if set(request.query_params) - {"dt_workspace"}:
        raise SchoolError("INVALID_INPUT", 400)
    with database.transaction(write=False) as db:
        return rewards.achievements(db, current)
