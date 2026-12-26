"""School access requires local authentication even on single-user hosts."""

from fastapi import APIRouter, Depends, HTTPException, Request

from deeptutor.school_learning import SchoolToday

from . import controls, family, textbooks
from .dependencies import SchoolRoute, learner_id

router = APIRouter(route_class=SchoolRoute)
# The lazy route index consumes flat, prefix-free module routes.
router.routes.extend(family.router.routes)
router.routes.extend(controls.router.routes)
router.routes.extend(textbooks.router.routes)


@router.get("/me/today")
def school_today(request: Request, _: str = Depends(learner_id)) -> SchoolToday:
    if set(request.query_params) - {"dt_workspace"}:
        raise HTTPException(status_code=400, detail="Today does not accept query parameters")
    return SchoolToday(assignments=[])
