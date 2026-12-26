"""Use the existing Practice scheduler with the school's fixed, elapsed-day intervals."""

from datetime import datetime, timezone

from deeptutor.learning.models import KnowledgeType
from deeptutor.learning.scheduler import SpacedRepetitionScheduler


def check_due_at(anchor: datetime, days: int) -> datetime:
    if days not in (2, 3, 7):
        raise ValueError("School review intervals are two, three or seven days")
    kind = KnowledgeType.CONCEPT
    scheduler = SpacedRepetitionScheduler(interval_sequences={kind: [days]})
    # The upstream development shortcut measures days in seconds. School checks
    # always use actual elapsed days, including tests with an injected clock.
    scheduler.DEBUG_MODE = False
    state = scheduler.get_initial_state(kind, now=anchor.timestamp())
    return datetime.fromtimestamp(state.next_review_at, timezone.utc)
