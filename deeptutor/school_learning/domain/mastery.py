"""Version 1 of the Grade 4 rubric, replayed from authorised chronological history."""

from collections import defaultdict, deque
from datetime import datetime, timedelta
from typing import Literal, cast

from pydantic import BaseModel

from deeptutor.school_learning.domain.evidence import (
    RUBRIC_VERSION,
    Evidence,
    ProblemKind,
    Support,
    first_responses,
)
from deeptutor.school_learning.integrations.practice import check_due_at

PracticeKind = Literal["recall", "explain", "familiar", "unfamiliar"]
ReviewKind = Literal["early", "teach_back", "delayed"]
_PRACTICE: tuple[PracticeKind, ...] = ("recall", "explain", "familiar", "unfamiliar")


class SchoolAttemptResult(BaseModel):
    assessed_at: datetime
    kind: ProblemKind
    correct: bool | None
    reasoning: bool | None
    support: Support
    translated: bool
    repeated: bool


class SchoolRecallCheck(BaseModel):
    state: Literal["untested", "incomplete", "met", "review"]
    due_at: datetime | None
    delay_seconds: int | None
    hits: int
    count: int


class SchoolMastery(BaseModel):
    rubric_version: int
    level: int
    established_at: datetime | None
    latest: SchoolAttemptResult | None
    results: list[SchoolAttemptResult]
    attempted: int
    correct: int
    recalls: int
    reasoned_successes: int
    transfer_attempts: int
    transfers: int
    reasoned_transfers: int
    independent_successes: int
    assisted: int
    unresolved: int
    early: SchoolRecallCheck
    delayed: SchoolRecallCheck
    day_seven_hits: int | None
    teach_back: bool
    teach_back_attempted: bool
    familiar_hits: int
    familiar_count: int
    corrections: int
    due: list[ReviewKind]
    practice_kind: PracticeKind


def _check(
    anchor: datetime | None,
    days: int,
    results: list[Evidence],
    *,
    early: bool = False,
) -> SchoolRecallCheck:
    due = check_due_at(anchor, days) if anchor else None
    count = len(results)
    hits = sum(
        item.independent_success and (not early or item.reasoning is True) for item in results
    )
    seconds = (
        int((results[-1].assessed_at - anchor).total_seconds()) if results and anchor else None
    )
    state: Literal["untested", "incomplete", "met", "review"]
    if not results:
        state = "untested"
    elif count < (1 if early else 5):
        state = "incomplete"
    else:
        state = "met" if hits >= (1 if early else 4) else "review"
    return SchoolRecallCheck(state=state, due_at=due, delay_seconds=seconds, hits=hits, count=count)


def _early_check(first: list[Evidence], days: int) -> SchoolRecallCheck:
    anchor: datetime | None = None
    checked: list[Evidence] = []
    for item in first:
        if item.kind in _PRACTICE and item.correct and (anchor is None or checked):
            anchor = item.assessed_at
            checked = []
        if (
            item.kind == "early"
            and anchor
            and not checked
            and item.assessed_at >= check_due_at(anchor, days)
        ):
            checked = [item]
            if item.independent_success and item.reasoning is True:
                break
    return _check(anchor, days, checked, early=True)


def _deep_check(
    first: list[Evidence], advanced_at: datetime | None
) -> tuple[SchoolRecallCheck, int | None, datetime | None, datetime | None]:
    """Never pool the best answers from several sets or replace the pilot's first result."""
    if advanced_at is None:
        return _check(None, 7, []), None, None, None
    due = check_due_at(advanced_at, 7)
    sets: dict[str, list[Evidence]] = defaultdict(list)
    current: list[Evidence] = []
    teach_back = None
    day_seven_hits = None
    passed_at = None
    for item in first:
        if item.assessed_at < due:
            continue
        if item.kind == "teach_back" and item.independent_success and item.reasoning is True:
            teach_back = teach_back or item.assessed_at
        if item.kind != "delayed" or passed_at:
            continue
        group = sets[item.session_id]
        if len(group) >= 5:
            continue
        group.append(item)
        current = group
        if len(group) == 5:
            hits = sum(response.independent_success for response in group)
            if day_seven_hits is None and item.assessed_at < due + timedelta(days=1):
                day_seven_hits = hits
            if hits >= 4:
                passed_at = item.assessed_at
    return _check(advanced_at, 7, current), day_seven_hits, teach_back, passed_at


def _results(history: list[Evidence]) -> list[SchoolAttemptResult]:
    seen: set[str] = set()
    rows: list[SchoolAttemptResult] = []
    for item in history:
        rows.append(
            SchoolAttemptResult(
                assessed_at=item.assessed_at,
                kind=item.kind,
                correct=item.correct,
                reasoning=item.reasoning,
                translated=item.translated,
                support=item.support,
                repeated=item.problem_id in seen and item.correction_of is None,
            )
        )
        seen.add(item.problem_id)
    return rows


def evaluate(history: list[Evidence], *, now: datetime, recall_days: int) -> SchoolMastery:
    """Evaluate one objective. An ordinary mistake later cannot erase a demonstrated level."""
    history = [item for item in history if item.assessed_at <= now]
    # An ambiguous submission remains visible as an attempt in the activity log.
    # It cannot provide a missing fourth or fifth *assessed* problem.
    first = [item for item in first_responses(history) if item.correct is not None]
    reached: list[datetime] = []
    recalls = advanced_transfers = 0
    familiar: deque[bool] = deque(maxlen=4)
    for item in first:
        if item.kind == "recall" and item.independent_success:
            recalls += 1
            if not reached and recalls >= 2:
                reached.append(item.assessed_at)
        elif item.kind == "explain" and len(reached) == 1:
            if item.independent_success and item.reasoning is True:
                reached.append(item.assessed_at)
        elif item.kind == "familiar" and len(reached) >= 2:
            familiar.append(item.independent_success)
            if len(reached) == 2 and len(familiar) == 4 and sum(familiar) >= 3:
                reached.append(item.assessed_at)
        elif (
            item.kind == "unfamiliar"
            and item.independent_success
            and item.reasoning is True
            and len(reached) == 3
        ):
            advanced_transfers += 1
            if advanced_transfers >= 2:
                reached.append(item.assessed_at)

    early = _early_check(first, recall_days)
    advanced = reached[3] if len(reached) >= 4 else None
    delayed, day_seven_hits, teach_back, passed_at = _deep_check(first, advanced)
    due: list[ReviewKind] = []
    if teach_back and passed_at:
        reached.append(max(teach_back, passed_at))
    elif delayed.due_at and now >= delayed.due_at:
        if not teach_back:
            due.append("teach_back")
        if not passed_at:
            due.append("delayed")
    elif early.state == "untested" and early.due_at and now >= early.due_at:
        due.append("early")

    results = _results(history)
    latest = results[-1] if results else None
    practice = _PRACTICE[min(len(reached), 3)]
    if latest and (latest.correct is False or latest.support == "correction"):
        # A late error warrants another chance, but must not skip missing prerequisites.
        if latest.kind in _PRACTICE[: len(reached) + 1]:
            practice = cast(PracticeKind, latest.kind)
    transfer_attempts = [item for item in first if item.kind == "unfamiliar"]
    transfers = [item for item in transfer_attempts if item.independent_success]
    return SchoolMastery(
        rubric_version=RUBRIC_VERSION,
        level=len(reached),
        established_at=reached[-1] if reached else None,
        latest=latest,
        results=results,
        attempted=len(first),
        correct=sum(item.correct is True for item in first),
        recalls=recalls,
        reasoned_successes=sum(
            item.independent_success and item.reasoning is True for item in first
        ),
        transfer_attempts=len(transfer_attempts),
        transfers=len(transfers),
        reasoned_transfers=sum(item.reasoning is True for item in transfers),
        independent_successes=sum(item.independent_success for item in first),
        assisted=sum(item.support == "assisted" for item in first),
        unresolved=sum(item.support == "unresolved" for item in first),
        early=early,
        delayed=delayed,
        day_seven_hits=day_seven_hits,
        teach_back=teach_back is not None,
        teach_back_attempted=bool(
            delayed.due_at
            and any(row.kind == "teach_back" and row.assessed_at >= delayed.due_at for row in first)
        ),
        familiar_hits=sum(familiar),
        familiar_count=len(familiar),
        corrections=sum(
            item.correct is True
            and (
                item.correction_of is not None
                or (item.kind == "error_puzzle" and item.reasoning is True)
            )
            for item in history
        ),
        due=due,
        practice_kind=practice,
    )
