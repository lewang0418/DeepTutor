"""A separate response per child keeps household refreshes and retries isolated."""

from fastapi import APIRouter, Depends

from deeptutor.school_learning.application import insights as service
from deeptutor.school_learning.contracts.insights import SchoolInsights
from deeptutor.school_learning.storage import database

from .dependencies import SchoolRoute, parent_id

router = APIRouter(route_class=SchoolRoute)


@router.get("/students/{student_id}/insights")
def insights(student_id: str, current: str = Depends(parent_id)) -> SchoolInsights:
    with database.transaction(write=False) as db:
        return service.report(db, current, student_id)
