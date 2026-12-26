"""Common gates for school requests, including binary previews and failed requests."""

from collections.abc import Callable, Coroutine
from contextlib import nullcontext
from ipaddress import ip_address
import sqlite3
from typing import Any

from fastapi import Depends, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute
from starlette.requests import HTTPConnection

from deeptutor.api.routers.auth import require_auth
from deeptutor.modules import catalog
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.operations import Event, Timing, count, timed
from deeptutor.school_learning.security import require_authority, require_student
from deeptutor.school_learning.storage.database import transaction
from deeptutor.services import auth
from deeptutor.services.auth import TokenPayload

PRIVATE = {
    "Cache-Control": "private, no-store",
    "X-Robots-Tag": "noindex, nofollow",
    "X-Content-Type-Options": "nosniff",
}


def _error(code: str, status: int) -> HTTPException:
    return HTTPException(
        status,
        detail={"error_code": code, "message": code, "retryable": status == 503},
        headers=PRIVATE,
    )


def secure_transport(request: HTTPConnection) -> bool:
    if request.url.scheme in {"https", "wss"}:
        return True
    if not request.client:
        return False
    try:
        return ip_address(request.client.host).is_loopback
    except ValueError:
        # Non-network ASGI clients, including Starlette's in-process test client.
        return request.client.host == "testclient"


class SchoolRoute(APIRoute):
    def get_route_handler(self) -> Callable[[Request], Coroutine[Any, Any, Response]]:
        handle = super().get_route_handler()

        async def secured(request: Request) -> Response:
            if not catalog.module_enabled("school-learning"):
                raise _error("RESOURCE_NOT_FOUND", 404)
            if not secure_transport(request):
                raise _error("SECURE_TRANSPORT_REQUIRED", 403)
            if request.headers.get("sec-fetch-site") == "cross-site":
                raise _error("ACCESS_DENIED", 403)
            try:
                response = await handle(request)
            except SchoolError as error:
                raise _error(error.code, error.status) from None
            except RequestValidationError:
                # FastAPI's default validation response includes the submitted values.
                raise _error("INVALID_INPUT", 422) from None
            except sqlite3.OperationalError:
                raise _error("SCHOOL_STORAGE_UNAVAILABLE", 503) from None
            except HTTPException as error:
                error.headers = {**(error.headers or {}), **PRIVATE}
                raise
            response.headers.update(PRIVATE)
            return response

        answer = self.name == "check_lesson_answer"
        saving = answer or self.name == "save_lesson_draft"

        async def measured(request: Request) -> Response:
            # Include dependency checks, lock waits and the final transaction commit.
            with timed(Timing.API), timed(Timing.FEEDBACK) if answer else nullcontext():
                try:
                    return await secured(request)
                except HTTPException as error:
                    detail: object = error.detail
                    code = detail.get("error_code") if isinstance(detail, dict) else None
                    if error.status_code == 401 or (
                        error.status_code == 403
                        and code
                        in (None, "ACCESS_DENIED", "PROCESSING_DENIED", "SECURE_TRANSPORT_REQUIRED")
                    ):
                        count(Event.ACCESS_DENIED)
                    if saving and error.status_code >= 500:
                        count(Event.SAVE_FAILED)
                    raise
                except Exception:
                    if saving:
                        count(Event.SAVE_FAILED)
                    raise

        return measured


def school_user(
    request: HTTPConnection, current: TokenPayload | None = Depends(require_auth)
) -> TokenPayload:
    if current is None or auth.POCKETBASE_ENABLED:
        raise SchoolError("ACCESS_DENIED")
    expected = request.headers.get("x-school-principal")
    if expected is not None and current.user_id != expected:
        raise SchoolError("ACCESS_DENIED")
    record = auth.get_user_info(current.username)
    if (
        not record
        or record["id"] != current.user_id
        or record["role"] != current.role
        or record["disabled"]
    ):
        raise SchoolError("ACCESS_DENIED")
    return current


def admin_id(current: TokenPayload = Depends(school_user)) -> str:
    if current.role != "admin":
        raise SchoolError("ACCESS_DENIED")
    return current.user_id


def parent_id(current: TokenPayload = Depends(school_user)) -> str:
    with transaction(write=False) as db:
        require_authority(db, current.user_id)
    return current.user_id


def learner_id(current: TokenPayload = Depends(school_user)) -> str:
    with transaction() as db:
        require_student(db, current.user_id)
    return current.user_id
