"""School access requires an authenticated local learner even on single-user hosts."""

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from deeptutor.api.routers.auth import _require_local_learner, require_auth
from deeptutor.modules import catalog
from deeptutor.school_learning import SchoolToday
from deeptutor.services.auth import TokenPayload

router = APIRouter()


@router.get("/me/today")
def school_today(
    request: Request,
    response: Response,
    current: TokenPayload | None = Depends(require_auth),
) -> SchoolToday:
    if not catalog.module_enabled("school-learning"):
        raise HTTPException(status_code=404, detail="Module unavailable")
    if current is None:
        raise HTTPException(status_code=403, detail="School Learning requires authentication")
    _require_local_learner(current)
    if set(request.query_params) - {"dt_workspace"}:
        raise HTTPException(status_code=400, detail="Today does not accept query parameters")
    response.headers["Cache-Control"] = "private, no-store"
    return SchoolToday(assignments=[])
