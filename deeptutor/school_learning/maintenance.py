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


async def _run() -> None:
    while True:
        try:
            # Hosts that never use the module should not acquire a new database.
            if (school_root() / "school_learning.sqlite3").is_file():
                await asyncio.to_thread(maintain)
                await asyncio.to_thread(reconcile_links)
                await asyncio.to_thread(recover)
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
