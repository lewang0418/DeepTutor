"""Work on one private import without holding SQLite locks during parsing or recognition."""

import asyncio
from dataclasses import dataclass, replace
import hashlib
from pathlib import Path
import tempfile

from pydantic import ValidationError

from deeptutor.runtime.isolated_worker import IsolatedWorkerError, run_in_isolated_process_sync
from deeptutor.school_learning import security
from deeptutor.school_learning.contracts.textbooks import SchoolPageIssue
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.ingestion import recognition
from deeptutor.school_learning.ingestion.documents import FULL, RenderedPage
from deeptutor.school_learning.operations import Event, Timing, count, timed
from deeptutor.school_learning.security import providers
from deeptutor.school_learning.storage import database
from deeptutor.school_learning.storage import imports as leases
from deeptutor.school_learning.storage import textbooks as store


@dataclass(frozen=True)
class Lease:
    import_id: str
    token: str
    student_id: str
    file_type: str
    checksum: str
    retake: bool
    local_only: bool


def claim(import_id: str) -> Lease | None:
    with database.transaction() as db:
        try:
            job = store.get_job(db, import_id)
            security.require_parent(db, job["parent_id"], job["student_id"], "assign_materials")
        except SchoolError:
            try:
                store.cancel_job(db, import_id)
            except SchoolError:
                pass
            return None
        token = database.new_id()
        if leases.acquire(db, job, token):
            return Lease(
                import_id,
                token,
                job["student_id"],
                job["file_type"],
                job["checksum"],
                job["replace_id"] is not None,
                bool(job["local_only"]),
            )
        # A lost lease after a provider call is committed for manual review.
        interrupted = job["status"] == "working" and store.get_job(db, import_id)["status"] in (
            "reconcile",
            "failed",
        )
    if interrupted:
        count(Event.IMPORT_FAILED)
    return None


def renew(lease: Lease) -> bool:
    with database.transaction() as db:
        job = store.get_job(db, lease.import_id)
        security.require_parent(db, job["parent_id"], job["student_id"], "assign_materials")
        return leases.renew(db, lease.import_id, lease.token)


async def _vision(lease: Lease, page: RenderedPage, directory: Path) -> tuple[RenderedPage, bool]:
    image_data = recognition.prepare(directory / page.image_key)
    with database.transaction() as db:
        job = store.get_job(db, lease.import_id)
        security.require_parent(db, job["parent_id"], job["student_id"], "assign_materials")
        try:
            config = providers.authorized_config(db, lease.student_id, "recognition")
        except (SchoolError, ValueError):
            return page, False
        if not leases.renew(db, lease.import_id, lease.token, dispatch=True):
            raise SchoolError("SUBMISSION_CONFLICT", 409)
    try:
        async with asyncio.timeout(60):
            with timed(Timing.PROVIDER):
                content = await recognition.transcribe(config, image_data)
    except ValidationError:
        page.content.issues.append(SchoolPageIssue(code="uncertain", box=FULL))
        return page, False
    except Exception:
        # The provider may have processed this page. Never retry an unknown effect.
        page.content.issues.append(SchoolPageIssue(code="provider", box=FULL))
        return page, True
    content.issues = [
        issue for issue in page.content.issues if issue.code in ("blur", "crop")
    ] + content.issues
    if len(content.issues) > 30:
        content.issues = [SchoolPageIssue(code="uncertain", box=FULL)]
    return replace(page, content=content), False


def _commit(lease: Lease, pages: list[RenderedPage], staging: Path, uncertain: bool) -> None:
    with database.transaction() as db:
        job = store.get_job(db, lease.import_id)
        security.require_parent(db, job["parent_id"], job["student_id"], "assign_materials")
        if not leases.finish(
            db,
            lease.import_id,
            lease.token,
            "reconcile" if uncertain else "review",
            "PROVIDER_UNCERTAIN" if uncertain else None,
        ):
            return
        root = store.material_dir(lease.student_id)
        for page in pages:
            store.save_render(db, job, page)
            (staging / page.image_key).replace(store.asset(root, page.image_key))
    if uncertain:
        count(Event.IMPORT_FAILED)


def _failure(lease: Lease, code: str, *, permanent: bool = False) -> None:
    with database.transaction() as db:
        job = store.get_job(db, lease.import_id)
        if job["dispatching"]:
            state = "reconcile"
        elif permanent or job["attempts"] >= 3:
            state = "failed"
        else:
            state = "retry"
        recorded = leases.finish(db, lease.import_id, lease.token, state, code)
        if recorded and state == "failed":
            store.asset(store.material_dir(lease.student_id), lease.import_id).unlink(
                missing_ok=True
            )
    if recorded and state in ("failed", "reconcile"):
        count(Event.IMPORT_FAILED)


def _process(lease: Lease) -> None:
    root = store.material_dir(lease.student_id)
    path = store.asset(root, lease.import_id)
    with path.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != lease.checksum:
            raise ValueError("Source changed")
    with tempfile.TemporaryDirectory(prefix="render-", dir=root) as temp:
        staging = Path(temp)
        pages = run_in_isolated_process_sync(
            "deeptutor.school_learning.ingestion.documents:render",
            path,
            lease.file_type,
            staging,
            timeout=120,
        )
        if lease.retake and len(pages) != 1:
            raise ValueError("Retake must replace one page")
        uncertain = False
        for idx, page in enumerate(pages):
            if not renew(lease):
                return
            if (
                not lease.local_only
                and not uncertain
                and not any(r.text for r in page.content.regions)
            ):
                pages[idx], uncertain = asyncio.run(_vision(lease, page, staging))
        _commit(lease, pages, staging, uncertain)


def run_import(import_id: str) -> None:
    """FastAPI dispatches this synchronous worker after sending the queued status."""
    try:
        lease = claim(import_id)
        if not lease:
            return
        try:
            _process(lease)
        except (SchoolError, ValueError, FileNotFoundError):
            _failure(lease, "INVALID_SOURCE", permanent=True)
        except IsolatedWorkerError as exc:
            _failure(lease, "INVALID_SOURCE", permanent=exc.remote_type == "ValueError")
        except (OSError, TimeoutError):
            _failure(lease, "TEMPORARY_FAILURE")
    except SchoolError:
        # Deleted or quarantined while processing. No work may be delivered.
        return


def recover() -> None:
    """Bound each maintenance pass. Every claim revalidates the original owner."""
    if (database.school_root() / "quarantine").exists():
        return
    with database.transaction(write=False) as db:
        ready = leases.due(db, limit=8)
    for import_id in ready:
        run_import(import_id)
