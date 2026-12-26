"""Common gates for school requests, including binary previews and failed requests."""

from collections.abc import Awaitable, Callable
from ipaddress import ip_address
import sqlite3

from fastapi import Depends, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute
from starlette.requests import HTTPConnection

from deeptutor.api.routers.auth import require_auth
from deeptutor.modules import catalog
from deeptutor.school_learning.errors import SchoolError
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
    def get_route_handler(self) -> Callable[[Request], Awaitable[Response]]:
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

        return secured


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
