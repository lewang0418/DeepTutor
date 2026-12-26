"""Single-leader startup reconciliation and periodic household retention."""

import asyncio
import logging
from typing import Any

from deeptutor.school_learning.application.enrollment import reconcile_links
from deeptutor.school_learning.application.student_data import maintain
from deeptutor.school_learning.jobs.imports import recover
from deeptutor.school_learning.storage.database import school_root

logger = logging.getLogger(__name__)
_tasks: dict[int, asyncio.Task[None]] = {}


async def _cycle() -> None:
    root = school_root()
    # Hosts that never use the module should not acquire a new database.
    if not (root / "school_learning.sqlite3").is_file():
        return
    for stage, work in (
        ("retention", maintain),
        ("guardian reconciliation", reconcile_links),
        ("import recovery", recover),
    ):
        if (root / "quarantine").exists():
            return
        try:
            await asyncio.to_thread(work)
        except Exception:
            # Exception messages may contain private paths or credentials.
            # Let the remaining stages run their own access checks.
            logger.warning("School %s deferred. Verify storage and schema offline.", stage)


async def _run() -> None:
    while True:
        try:
            await _cycle()
        except Exception:
            logger.warning("School maintenance deferred. Verify storage and schema offline.")
        await asyncio.sleep(900)


async def start_school(owner: Any) -> None:
    if id(owner) not in _tasks:
        _tasks[id(owner)] = asyncio.create_task(_run(), name="school-maintenance")


async def stop_school(owner: Any) -> None:
    task = _tasks.pop(id(owner), None)
    if task:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
