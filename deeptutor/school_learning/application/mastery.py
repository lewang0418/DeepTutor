"""School evidence follows the lesson transaction and the current verified scope."""

from datetime import datetime
from sqlite3 import Connection, Row

from deeptutor.school_learning import security
from deeptutor.school_learning.application import assignment_service, rewards
from deeptutor.school_learning.contracts.assignments import AssignmentObjective, AssignmentScope
from deeptutor.school_learning.contracts.mastery import (
    ObservationAssignment,
    ObservedResponse,
    SchoolAssignmentProgress,
    SchoolEvaluation,
    SchoolObjectiveProgress,
    SchoolProgress,
    SchoolReview,
    SchoolReviewQueue,
    SchoolTeachingMatch,
)
from deeptutor.school_learning.domain import learning_time
from deeptutor.school_learning.domain.evidence import Evidence, reconcile
from deeptutor.school_learning.domain.mastery import evaluate
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.security import privacy
from deeptutor.school_learning.storage import database, evidence


def permitted_history(
    db: Connection, student_id: str, scopes: list[AssignmentScope]
) -> dict[str, list[Evidence]]:
    """One current, authorised projection for progress, reports, awards and practice."""
    settings = security.settings(db, student_id)
    active = {
        (scope.assignment_id, scope.scope_version, objective.objective_id)
        for scope in scopes
        if scope.student_id == student_id
        for objective in scope.objectives
    }
    by_objective: dict[str, list[Evidence]] = {key[2]: [] for key in active}
    if not settings.progress or not active:
        return by_objective
    now = database.now()
    originals: set[str] = set()
    for fact in evidence.history(db, student_id, privacy.cutoff(db, student_id)):
        if fact.assessed_at > now:
            continue
        if (fact.assignment_id, fact.scope_version, fact.objective_id) not in active:
            continue
        # A correction is deleted with its original. Respect that dependency
        # on reads too, even if the maintenance job has not run yet.
        if fact.correction_of is None:
            originals.add(fact.attempt_id)
        elif fact.correction_of not in originals:
            continue
        if not settings.reasoning:
            fact = fact.model_copy(
                update={"misconception": None, "reasoning": fact.reasoning or None}
            )
        by_objective[fact.objective_id].append(fact)
    return by_objective


def _evaluator(db: Connection, parent_id: str, student_id: str) -> None:
    security.require_parent(db, parent_id, student_id, "view_reports")
    security.require_parent(db, parent_id, student_id, "manage_student_data")
    if not security.settings(db, student_id).progress:
        raise SchoolError("PROGRESS_DISABLED")


def observe(
    db: Connection, parent_id: str, student_id: str, assignment_id: str, *, enabled: bool
) -> None:
    _evaluator(db, parent_id, student_id)
    scope = assignment_service.resolve_scope(db, student_id, assignment_id)
    if enabled:
        evidence.request_observation(
            db, student_id, assignment_id, scope.scope_version, parent_id, database.now()
        )
    else:
        evidence.cancel_observation(db, student_id, assignment_id)


def claim_observed(db: Connection, student_id: str, assignment_id: str) -> bool:
    """Consume only on session creation, in the same write transaction."""
    scope = assignment_service.resolve_scope(db, student_id, assignment_id)
    waiting = evidence.observers(db, student_id, privacy.cutoff(db, student_id), database.now())
    parent_id = waiting.get((assignment_id, scope.scope_version))
    if not parent_id:
        return False
    evidence.cancel_observation(db, student_id, assignment_id)
    try:
        _evaluator(db, parent_id, student_id)
    except SchoolError:
        return False
    return True


def evaluation(db: Connection, parent_id: str, student_id: str) -> SchoolEvaluation:
    _evaluator(db, parent_id, student_id)
    scopes = assignment_service.assigned_scopes(db, student_id)
    pending = evidence.observers(db, student_id, privacy.cutoff(db, student_id), database.now())
    history = permitted_history(db, student_id, scopes)
    rows = sorted(
        (
            item
            for events in history.values()
            for item in events
            if item.observed and item.correction_of is None
        ),
        key=lambda item: item.assessed_at,
    )
    return SchoolEvaluation(
        assignments=[
            ObservationAssignment(
                assignment_id=scope.assignment_id,
                book=scope.book_title,
                deadline=scope.deadline,
                objectives=[objective.goal for objective in scope.objectives],
                pending=(scope.assignment_id, scope.scope_version) in pending,
            )
            for scope in scopes
        ],
        responses=[
            ObservedResponse(
                attempt_id=row.attempt_id,
                label=row.label,
                teaching=row.teaching,
            )
            for row in rows
        ],
    )


def match(db: Connection, parent_id: str, student_id: str, report: SchoolTeachingMatch) -> None:
    """Match the local pilot sheet. A guardian cannot widen the evidence payload."""
    _evaluator(db, parent_id, student_id)
    scopes = assignment_service.assigned_scopes(db, student_id)
    history = permitted_history(db, student_id, scopes)
    for events in history.values():
        for item in events:
            if item.attempt_id != report.attempt_id or not item.observed or item.correction_of:
                continue
            reconciled = reconcile(item.teaching, report.teaching)
            if reconciled != item.teaching:
                evidence.record_teaching(db, student_id, report.attempt_id, reconciled)
                rewards.reconcile(
                    db,
                    [
                        row.model_copy(update={"teaching": reconciled})
                        if row.attempt_id == item.attempt_id
                        else row
                        for row in events
                    ],
                )
            return
    raise SchoolError("RESOURCE_NOT_FOUND", 404)


def record_evidence(
    db: Connection,
    *,
    student_id: str,
    assignment_id: str,
    scope_version: int,
    objective_id: str,
    attempt_id: str,
    problem_id: str,
    kind: str,
    correct: bool | None,
    reasoning: bool | None,
    translated: bool,
    helped: bool,
    label: str,
    session_id: str,
    misconception: str | None = None,
    correction_of: str | None = None,
    family: str = "fractions",
    observed: bool = False,
    difficulty: str = "standard",
) -> list[str]:
    """Record a validated outcome once, before the lesson transaction commits."""
    scope = assignment_service.resolve_scope(db, student_id, assignment_id, scope_version)
    goal = next((o for o in scope.objectives if o.objective_id == objective_id), None)
    if goal is None or family not in (goal.concept, "fractions"):
        raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
    settings = security.settings(db, student_id)
    if not settings.progress:
        return []
    learning_time.require_practice(db, student_id, assignment_id)
    if correction_of is not None:
        history = permitted_history(db, student_id, [scope])[objective_id]
        if not any(
            row.attempt_id == correction_of
            and row.correction_of is None
            and row.problem_id == problem_id
            and row.session_id == session_id
            and row.kind == kind
            for row in history
        ):
            # A parent may have cleared progress between an answer and its correction.
            # Allow the lesson to continue without resurrecting the expired assessment.
            return []
    fact = Evidence.model_validate(
        dict(
            attempt_id=attempt_id,
            student_id=student_id,
            assignment_id=assignment_id,
            objective_id=objective_id,
            scope_version=scope_version,
            session_id=session_id,
            problem_id=problem_id,
            family=goal.concept,
            kind=kind,
            difficulty=difficulty,
            assessed_at=database.now(),
            correct=correct,
            reasoning=reasoning if settings.reasoning else reasoning or None,
            translated=translated,
            helped=helped,
            observed=observed,
            label=label if observed and not correction_of else "",
            misconception=misconception if settings.reasoning else None,
            correction_of=correction_of,
        )
    )
    if not evidence.append(db, fact):
        return []
    history = permitted_history(db, student_id, [scope])[objective_id]
    return rewards.reconcile(db, history, submitted=fact, recall_days=goal.recall_days)


def review_is_current(
    db: Connection, scope: AssignmentScope, objective: AssignmentObjective, session: Row
) -> bool:
    """An old review cannot borrow a new due date after its prerequisites disappear."""
    kind = session["kind"]
    if kind in ("normal", "practice"):
        return True
    history = permitted_history(db, scope.student_id, [scope])[objective.objective_id]
    now = database.now()
    grade = evaluate(history, now=now, recall_days=objective.recall_days)
    check = grade.early if kind == "early" else grade.delayed
    opened = datetime.fromisoformat(session["created_at"])
    if check.due_at is None or not check.due_at <= opened <= now:
        return False
    # Submitting a check removes it from the queue. Its own feedback, including
    # clarification and correction, remains available for the same eligible set.
    return kind in grade.due or any(item.session_id == session["session_id"] for item in history)


def require_review(
    db: Connection, student_id: str, assignment_id: str, objective_id: str, kind: str
) -> str:
    """The client requests a practice mode, never the grade or academic task to apply."""
    security.require_student(db, student_id)
    scope = assignment_service.resolve_scope(db, student_id, assignment_id)
    goal = next((g for g in scope.objectives if g.objective_id == objective_id), None)
    if goal is None:
        raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
    if not security.settings(db, student_id).progress:
        raise SchoolError("PROGRESS_DISABLED")
    learning_time.require_practice(db, student_id, assignment_id)
    history = permitted_history(db, student_id, [scope])[objective_id]
    result = evaluate(history, now=database.now(), recall_days=goal.recall_days)
    if kind == "practice":
        return result.practice_kind
    if kind not in result.due:
        raise SchoolError("REVIEW_UNAVAILABLE", 409)
    return kind


def project(
    db: Connection,
    student_id: str,
    scopes: list[AssignmentScope],
    history: dict[str, list[Evidence]],
) -> SchoolProgress:
    """Read-only projection shared with authorised parent reports."""
    from deeptutor.school_learning.application.lessons import summary

    recording = security.settings(db, student_id).progress
    moment = database.now()
    cutoff = privacy.cutoff(db, student_id)
    assignments: list[SchoolAssignmentProgress] = []
    for scope in scopes:
        completed, total, activity = summary(
            db, student_id, scope.assignment_id, scope.scope_version
        )
        last_activity = datetime.fromisoformat(activity) if activity else None
        if not recording or last_activity is None or not cutoff < last_activity <= moment:
            last_activity = None
            completed = 0
        objectives: list[SchoolObjectiveProgress] = []
        untested: list[str] = []
        for objective in scope.objectives:
            grade = evaluate(
                history[objective.objective_id], now=moment, recall_days=objective.recall_days
            )
            if grade.attempted == 0:
                untested.append(objective.goal)
            if grade.latest is not None and (
                last_activity is None or grade.latest.assessed_at > last_activity
            ):
                last_activity = grade.latest.assessed_at
            objectives.append(
                SchoolObjectiveProgress(
                    objective_id=objective.objective_id,
                    goal=objective.goal,
                    target=objective.target,
                    mastery=grade,
                    needs_practice=grade.level < objective.target
                    or (
                        grade.latest is not None
                        and (
                            grade.latest.correct is not True or grade.latest.support == "correction"
                        )
                    )
                    or grade.early.state == "review"
                    or grade.delayed.state == "review",
                )
            )
        assignments.append(
            SchoolAssignmentProgress(
                assignment_id=scope.assignment_id,
                title=scope.book_title,
                deadline=scope.deadline,
                completed=completed,
                total=total,
                last_activity=last_activity,
                blocked=learning_time.balance(db, student_id, scope.assignment_id).stopped,
                objectives=objectives,
                assessed=len(objectives) - len(untested),
                untested=untested,
                target_met=bool(objectives)
                and all(goal.mastery.level >= goal.target for goal in objectives),
            )
        )
    return SchoolProgress(recording=recording, assignments=assignments)


def progress(db: Connection, student_id: str) -> SchoolProgress:
    security.require_student(db, student_id)
    scopes = assignment_service.assigned_scopes(db, student_id)
    return project(db, student_id, scopes, permitted_history(db, student_id, scopes))


def queue(db: Connection, student_id: str) -> SchoolReviewQueue:
    """Derive due work from the same authoritative facts on each read. No duplicate job writes."""
    security.require_student(db, student_id)
    if not security.settings(db, student_id).progress:
        return SchoolReviewQueue(recording=False, reviews=[])
    scopes = assignment_service.assigned_scopes(db, student_id)
    history = permitted_history(db, student_id, scopes)
    reviews: list[SchoolReview] = []
    moment = database.now()
    for scope in scopes:
        blocked = learning_time.balance(db, student_id, scope.assignment_id).stopped
        for goal in scope.objectives:
            grade = evaluate(history[goal.objective_id], now=moment, recall_days=goal.recall_days)
            for kind in grade.due:
                reviews.append(
                    SchoolReview(
                        assignment_id=scope.assignment_id,
                        objective_id=goal.objective_id,
                        goal=goal.goal,
                        kind=kind,
                        blocked=blocked,
                    )
                )
    return SchoolReviewQueue(recording=True, reviews=reviews)
