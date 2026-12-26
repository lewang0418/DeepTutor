"""One authoritative school-lesson writer shared by REST and authorised tutoring turns."""

from dataclasses import dataclass
import hashlib
import json
import sqlite3
from typing import cast, get_args

from .. import security
from ..contracts.assignments import AssignmentObjective, AssignmentScope, ScopedSource
from ..contracts.lessons import (
    AttemptWork,
    LessonAnswer,
    LessonDraft,
    LessonOutcome,
    LessonStart,
    LessonState,
    LessonStatus,
    LessonSubmission,
    LessonTask,
    LessonView,
    Level,
    ProblemKind,
)
from ..domain import learning_time
from ..errors import SchoolError
from ..lessons import clear_progress, coaching, retire
from ..lessons.mathematics import Problem, assess, candidates
from ..operations import Event, count
from ..security import privacy
from ..security.providers import authorized_config
from ..storage import database, tutoring
from ..storage import lessons as repo
from . import assignment_service
from .mastery import claim_observed, record_evidence, require_review, review_is_current

_NORMAL: tuple[ProblemKind, ...] = (
    "recall",
    "recall",
    "explain",
    "familiar",
    "error_puzzle",
    "unfamiliar",
)


@dataclass(frozen=True)
class Activity:
    session: sqlite3.Row
    exercise: sqlite3.Row
    scope: AssignmentScope
    objective: AssignmentObjective
    source: ScopedSource
    problem: Problem


def _objective(scope: AssignmentScope, objective_id: str | None) -> AssignmentObjective:
    for objective in scope.objectives:
        if objective_id is None or objective_id == objective.objective_id:
            return objective
    raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)


def _source(
    scope: AssignmentScope, objective_id: str, exercise: sqlite3.Row | None = None
) -> ScopedSource:
    allowed = [source for source in scope.sources if objective_id in source.objective_ids]
    if allowed:
        # Multiple verified regions can share a page and revision. Reproduce
        # the exact position selected at generation within the pinned scope.
        if exercise is None:
            return allowed[0]
        source = allowed[exercise["position"] % len(allowed)]
        if source.page_id == exercise["page_id"] and source.revision == exercise["revision"]:
            return source
    raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)


def check_balance(db: sqlite3.Connection, student_id: str, assignment_id: str) -> None:
    """Inspecting a receipt is not a new practice heartbeat."""
    if learning_time.balance(db, student_id, assignment_id).stopped:
        raise SchoolError("LEARNING_TIME_EXHAUSTED")


def _check_retention(db: sqlite3.Connection, student_id: str) -> str:
    cutoff = privacy.cutoff(db, student_id)
    if not db.execute("PRAGMA query_only").fetchone()[0]:
        retire(db, student_id, cutoff)
    return cutoff.isoformat()


def require_current_review(db: sqlite3.Connection, item: Activity) -> None:
    if not review_is_current(db, item.scope, item.objective, item.session):
        raise SchoolError("REVIEW_UNAVAILABLE", 409)


def activity(
    db: sqlite3.Connection,
    student_id: str,
    exercise_id: str,
    *,
    active: bool = True,
    observe: bool = True,
) -> Activity:
    security.require_student(db, student_id)
    cutoff = _check_retention(db, student_id)
    exercise = repo.exercise(db, exercise_id)
    if exercise["updated_at"] <= cutoff:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    session = repo.session(db, student_id, exercise["session_id"])
    scope = assignment_service.resolve_scope(
        db, student_id, session["assignment_id"], session["scope_version"]
    )
    objective = _objective(scope, session["objective_id"])
    source = _source(scope, objective.objective_id, exercise)
    try:
        problem = Problem.model_validate_json(exercise["problem"])
    except ValueError:
        raise SchoolError("EXERCISE_UNAVAILABLE", 409) from None
    if problem.family != objective.concept or problem.problem_id != exercise["problem_id"]:
        raise SchoolError("ASSIGNMENT_SCOPE_CHANGED", 409)
    item = Activity(session, exercise, scope, objective, source, problem)
    if active:
        require_current_review(db, item)
        if (
            session["paused"]
            or session["finished"]
            or repo.current(db, session["session_id"])["exercise_id"] != exercise_id
        ):
            raise SchoolError("EXERCISE_CHANGED", 409)
        if observe:
            learning_time.require_practice(db, student_id, scope.assignment_id)
        else:
            check_balance(db, student_id, scope.assignment_id)
    return item


def _choose(
    db: sqlite3.Connection, session: sqlite3.Row, objective: AssignmentObjective, kind: ProblemKind
) -> Problem:
    return variants(db, session, objective, kind)[0]


def variants(
    db: sqlite3.Connection, session: sqlite3.Row, objective: AssignmentObjective, kind: ProblemKind
) -> list[Problem]:
    options = _available(db, session, objective, kind)
    if not options:
        raise SchoolError("PRACTICE_VARIANT_UNAVAILABLE", 409)
    return options


def _available(
    db: sqlite3.Connection, session: sqlite3.Row, objective: AssignmentObjective, kind: ProblemKind
) -> list[Problem]:
    permitted = security.settings(db, session["student_id"]).progress
    seen = repo.used_problems(db, session, progress=permitted)
    state = repo.guidance(db, session["session_id"])
    previous = None
    if state and state["planned_after"]:
        current = repo.current(db, session["session_id"])
        if state["planned_after"] == current["exercise_id"]:
            previous = Problem.model_validate_json(current["problem"])
    level: Level = "simpler" if state and state["difficulty"] == "simpler" else "standard"
    valid = []
    for problem in candidates(objective.concept, kind, level):
        if problem.problem_id not in seen and (not previous or coaching.varied(previous, problem)):
            valid.append(problem)
            if len(valid) == 4:
                break
    return valid


def _recover_practice(
    db: sqlite3.Connection, session: sqlite3.Row, objective: AssignmentObjective
) -> None:
    """Only an explicit Practice request may replace an exhausted, unissued step."""
    session_id = session["session_id"]
    exercise = repo.current(db, session_id)
    position = exercise["position"] + 1
    plan = json.loads(session["plan"])
    latest = _last(db, exercise["exercise_id"])
    if (
        not latest
        or latest.correct is None
        or latest.revision != exercise["draft_revision"]
        or position >= len(plan)
    ):
        return
    if _available(db, session, objective, plan[position]):
        return
    student = session["student_id"]
    item = activity(db, student, exercise["exercise_id"], active=False)
    if latest.correct and item.problem.reason_required and not latest.reasoning:
        return
    # Keep the same scope, source rotation, difficulty and distinct-problem
    # history. An unused recall can bridge an exhausted comparison set.
    preferred = require_review(
        db, student, session["assignment_id"], objective.objective_id, "practice"
    )
    state = repo.guidance(db, session_id)
    choices: tuple[ProblemKind, ...] = ("recall", "familiar", "explain")
    if not state or state["difficulty"] != "simpler":
        choices = (cast(ProblemKind, preferred), *choices)
    for kind in dict.fromkeys(choices):
        if kind == plan[position]:
            continue
        options = _available(db, session, objective, kind)
        if options:
            plan[position] = kind
            db.execute(
                "UPDATE school_lesson_sessions SET plan=? WHERE session_id=?",
                (json.dumps(plan), session_id),
            )
            move(db, item, options[0])
            return


def start(
    db: sqlite3.Connection, student_id: str, assignment_id: str, request: LessonStart
) -> LessonView:
    security.require_student(db, student_id)
    _check_retention(db, student_id)
    scope = assignment_service.resolve_scope(db, student_id, assignment_id)
    objective = _objective(scope, request.objective_id)
    source = _source(scope, objective.objective_id)
    recording = security.settings(db, student_id).progress
    if request.kind != "normal" and not recording:
        raise SchoolError("PROGRESS_DISABLED")
    existing = db.execute(
        """SELECT * FROM school_lesson_sessions WHERE student_id=? AND assignment_id=?
           AND scope_version=? AND objective_id=? AND kind=? ORDER BY rowid DESC LIMIT 1""",
        (student_id, assignment_id, scope.scope_version, objective.objective_id, request.kind),
    ).fetchone()
    if request.kind == "practice" and (existing is None or existing["finished"]):
        # A recommendation is another way back to pending remediation. Starting
        # a second stream would bypass the simpler exercise or lose its draft.
        existing = db.execute(
            """SELECT s.* FROM school_lesson_sessions s JOIN school_lesson_guidance g USING(session_id)
            WHERE s.student_id=? AND s.assignment_id=? AND s.scope_version=? AND s.objective_id=?
               AND s.kind='normal' AND s.finished=0 AND g.step IS NOT NULL""",
            (student_id, assignment_id, scope.scope_version, objective.objective_id),
        ).fetchone()
    if (
        existing
        and not existing["finished"]
        and not review_is_current(db, scope, objective, existing)
    ):
        # Release the one-open-session slot without deleting saved receipts.
        # The transaction rolls back unless a new check is actually due.
        db.execute(
            "UPDATE school_lesson_sessions SET finished=1, paused=1 WHERE session_id=?",
            (existing["session_id"],),
        )
        existing = None
    if existing is not None and (request.kind == "normal" or not existing["finished"]):
        session_id = existing["session_id"]
        if learning_time.balance(db, student_id, assignment_id).stopped:
            return view(db, student_id, session_id)
        if request.kind == "practice":
            _recover_practice(db, existing, objective)
        return resume(db, student_id, session_id)
    learning_time.require_practice(db, student_id, assignment_id)
    plan = list(_NORMAL)
    if request.kind != "normal":
        kind = require_review(db, student_id, assignment_id, objective.objective_id, request.kind)
        if kind not in get_args(ProblemKind):
            raise SchoolError("REVIEW_UNAVAILABLE", 409)
        plan = [cast(ProblemKind, kind)] * (5 if kind == "delayed" else 1)
    timestamp = database.now().isoformat()
    session_id = "school-session-" + database.new_id()
    observed = recording and claim_observed(db, student_id, assignment_id)
    db.execute(
        """INSERT INTO school_lesson_sessions
           (session_id,student_id,assignment_id,scope_version,objective_id,kind,plan,observed,created_at,updated_at)
           VALUES(?,?,?,?,?,?,?,?,?,?)""",
        (
            session_id,
            student_id,
            assignment_id,
            scope.scope_version,
            objective.objective_id,
            request.kind,
            json.dumps(plan),
            int(observed),
            timestamp,
            timestamp,
        ),
    )
    row = repo.session(db, student_id, session_id)
    if request.kind == "practice":
        repo.continue_practice(db, row)
    repo.insert_exercise(db, session_id, 0, _choose(db, row, objective, plan[0]), source)
    return view(db, student_id, session_id)


def resume(db: sqlite3.Connection, student_id: str, session_id: str) -> LessonView:
    session = repo.session(db, student_id, session_id)
    exercise = repo.current(db, session_id)
    activity(db, student_id, exercise["exercise_id"], active=False)
    if session["finished"]:
        check_balance(db, student_id, session["assignment_id"])
    else:
        learning_time.require_practice(db, student_id, session["assignment_id"])
        db.execute("UPDATE school_lesson_sessions SET paused=0 WHERE session_id=?", (session_id,))
    return view(db, student_id, session_id)


def _permitted(db: sqlite3.Connection, student_id: str, purpose: str) -> bool:
    try:
        authorized_config(db, student_id, purpose)
    except SchoolError:
        return False
    return True


def _response(response: LessonAnswer, save_reasoning: bool) -> LessonAnswer:
    return response if save_reasoning else LessonAnswer(answer=response.answer)


def _completed(exercise: sqlite3.Row, results: list[LessonOutcome]) -> int:
    # Position is the confirmed count even after historical attempts expire.
    return exercise["position"] + int(
        any(
            result.exercise_id == exercise["exercise_id"] and result.correct is not None
            for result in results
        )
    )


def _sessions(db: sqlite3.Connection, scope: AssignmentScope) -> dict[str, sqlite3.Row]:
    return {
        row["objective_id"]: row
        for row in db.execute(
            """SELECT * FROM school_lesson_sessions WHERE student_id=? AND assignment_id=?
           AND scope_version=? AND kind='normal' AND updated_at>? ORDER BY updated_at""",
            (
                scope.student_id,
                scope.assignment_id,
                scope.scope_version,
                privacy.cutoff(db, scope.student_id).isoformat(),
            ),
        )
    }


def _counts(db: sqlite3.Connection, session: sqlite3.Row | None) -> tuple[int, int]:
    if not session:
        return 0, len(_NORMAL)
    current = repo.current(db, session["session_id"])
    return _completed(current, repo.results(db, session["session_id"], session["student_id"])), len(
        json.loads(session["plan"])
    )


def statuses(db: sqlite3.Connection, student_id: str, assignment_id: str) -> list[LessonStatus]:
    security.require_student(db, student_id)
    _check_retention(db, student_id)
    scope = assignment_service.resolve_scope(db, student_id, assignment_id)
    balance = learning_time.balance(db, student_id, assignment_id)
    sessions = _sessions(db, scope)
    states = []
    for objective in scope.objectives:
        session = sessions.get(objective.objective_id)
        completed, total = _counts(db, session)
        states.append(
            LessonStatus(
                objective_id=objective.objective_id,
                objective=objective.goal,
                status="limit"
                if balance.stopped
                else "completed"
                if session and session["finished"]
                else "ongoing"
                if session
                else "new",
                session_id=session["session_id"] if session else None,
                completed=completed,
                total=total,
                scope_version=scope.scope_version,
                can_continue=balance.can_continue,
            )
        )
    return states


def summary(
    db: sqlite3.Connection,
    student_id: str,
    assignment_id: str,
    scope_version: int,
    objective_id: str | None = None,
) -> tuple[int, int, str | None]:
    """Counts for an already authorised parent progress projection."""
    scope = assignment_service.resolve_scope(db, student_id, assignment_id, scope_version)
    sessions = _sessions(db, scope) if security.settings(db, student_id).progress else {}
    finished = 0
    planned = 0
    latest = None
    for objective in scope.objectives:
        if objective_id is not None and objective.objective_id != objective_id:
            continue
        row = sessions.get(objective.objective_id)
        completed, total = _counts(db, row)
        finished += completed
        planned += total
        if row and (not latest or latest < row["updated_at"]):
            latest = row["updated_at"]
    return finished, planned, latest


def view(
    db: sqlite3.Connection, student_id: str, session_id: str, *, closing: bool = False
) -> LessonView:
    session = repo.session(db, student_id, session_id)
    exercise = repo.current(db, session_id)
    item = activity(db, student_id, exercise["exercise_id"], active=False)
    balance = learning_time.balance(db, student_id, session["assignment_id"])
    settings = security.settings(db, student_id)
    save_reasoning = settings.reasoning
    status: LessonState = (
        "limit"
        if balance.stopped
        else "completed"
        if session["finished"]
        else "summary"
        if session["paused"] or closing
        else "active"
    )
    total = len(json.loads(session["plan"]))
    results = repo.results(db, session_id, student_id)
    completed = _completed(exercise, results)
    last = results[-1] if results and results[-1].exercise_id == exercise["exercise_id"] else None
    task = None
    draft = None
    turn = None
    if status == "active":
        require_current_review(db, item)
        if not db.execute("PRAGMA query_only").fetchone()[0]:
            tutoring.expire(db, exercise["exercise_id"])
        task = LessonTask(
            exercise_id=exercise["exercise_id"],
            first_attempt_id=exercise["first_attempt_id"],
            page_id=item.source.page_id,
            printed_page=item.source.printed,
            question=item.problem.question,
            english=item.problem.english if item.scope.english else None,
            options=item.problem.options,
            reason_required=item.problem.reason_required,
            puzzle=item.problem.kind == "error_puzzle",
            simpler=item.problem.difficulty == "simpler",
            translated=bool(exercise["translated"]) and item.scope.english,
            help_available=tutoring.available(db, exercise["exercise_id"], "explain")
            and _permitted(db, student_id, "tutoring"),
            generation_available=completed < total
            and tutoring.available(db, exercise["exercise_id"], "generate")
            and _permitted(db, student_id, "generation"),
        )
        draft = LessonDraft(
            exercise_id=exercise["exercise_id"],
            revision=exercise["draft_revision"],
            response=_response(LessonAnswer.model_validate_json(exercise["draft"]), save_reasoning),
        )
        turn = db.execute(
            """SELECT turn_id,status FROM school_help_turns WHERE exercise_id=?
               AND created_at>? AND (status='running' OR (status='completed' AND action!='generate'))
               ORDER BY rowid DESC LIMIT 1""",
            (exercise["exercise_id"], privacy.cutoff(db, student_id).isoformat()),
        ).fetchone()
    return LessonView(
        session_id=session_id,
        assignment_id=item.scope.assignment_id,
        scope_version=item.scope.scope_version,
        objective_id=item.objective.objective_id,
        objective=item.objective.goal,
        completed=completed,
        total=total,
        status=status,
        exercise=task,
        draft=draft,
        last_result=last if status == "active" else None,
        results=results
        if not balance.stopped and (settings.progress or not session["finished"])
        else [],
        balance=balance,
        save_reasoning=save_reasoning,
        save_progress=settings.progress,
        help_turn=turn[0] if turn and (not last or turn["status"] == "running") else None,
    )


def _editable(db: sqlite3.Connection, item: Activity) -> str | None:
    """Return the original ID for an authorised clarification, never another first response."""
    latest = _last(db, item.exercise["exercise_id"])
    if latest is None:
        return item.exercise["first_attempt_id"]
    if latest.correct is not True or item.problem.reason_required and not latest.reasoning:
        return latest.correction_of or latest.attempt_id
    raise SchoolError("SUBMISSION_CONFLICT", 409)


def save_draft(
    db: sqlite3.Connection, student_id: str, session_id: str, request: LessonDraft
) -> LessonDraft:
    item = activity(db, student_id, request.exercise_id)
    if item.session["session_id"] != session_id:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    _editable(db, item)
    response = _response(request.response, security.settings(db, student_id).reasoning)
    if (
        request.revision + 1 == item.exercise["draft_revision"]
        and response.model_dump_json() == item.exercise["draft"]
    ):
        return request.model_copy(update={"revision": request.revision + 1, "response": response})
    repo.save(db, item.exercise, request.revision, response)
    return request.model_copy(update={"revision": request.revision + 1, "response": response})


def translate(db: sqlite3.Connection, student_id: str, exercise_id: str) -> LessonTask:
    item = activity(db, student_id, exercise_id)
    if not item.scope.english:
        raise SchoolError("TRANSLATION_DISABLED")
    db.execute("UPDATE school_exercises SET translated=1 WHERE exercise_id=?", (exercise_id,))
    task = view(db, student_id, item.session["session_id"]).exercise
    if task is None:
        raise SchoolError("LEARNING_TIME_EXHAUSTED")
    return task


def submit(
    db: sqlite3.Connection, student_id: str, exercise_id: str, request: LessonSubmission
) -> LessonOutcome:
    item = activity(db, student_id, exercise_id, active=False)
    check_balance(db, student_id, item.scope.assignment_id)
    digest = hashlib.sha256(request.model_dump_json().encode()).hexdigest()
    prior = repo.repeated(db, exercise_id, request.submission_id, digest)
    if prior:
        count(Event.DUPLICATE)
        return prior
    item = activity(db, student_id, exercise_id)
    if request.correction_of != _editable(db, item):
        raise SchoolError("SUBMISSION_CONFLICT", 409)
    response = request.response
    if not response.answer and not response.strokes:
        raise SchoolError("ANSWER_REQUIRED", 422)
    correction = request.correction_of is not None
    result = assess(item.problem, response, correction=correction)
    reason_needed = item.problem.needs_reason(correction=correction)
    if (
        result.correct
        and reason_needed
        and not (response.reasoning or response.strokes or response.model)
    ):
        raise SchoolError("REASONING_REQUIRED", 422)
    prefs = security.settings(db, student_id)
    reasoning = result.reasoning
    if reasoning is False and not (prefs.progress and prefs.reasoning):
        reasoning = None
    correct = result.correct
    if correction and correct and reason_needed and not reasoning:
        correct = None
    feedback = coaching.feedback(
        item.problem, correct=correct, reasoning=reasoning, correction=correction
    )
    stored = _response(response, prefs.reasoning)
    repo.save(db, item.exercise, request.revision, stored)
    outcome = LessonOutcome(
        attempt_id=database.new_id(),
        exercise_id=exercise_id,
        correct=correct,
        reasoning=reasoning,
        feedback=feedback,
        assisted=bool(item.exercise["helped"]),
        translated=bool(item.exercise["translated"]),
        correction_of=request.correction_of,
        events=[],
        revision=request.revision + 1,
    )
    repo.plan_follow_up(db, item.session, item.exercise, item.problem, outcome)
    repo.store_attempt(db, request, digest, stored, outcome)
    if prefs.progress:
        outcome.events = record_evidence(
            db,
            student_id=student_id,
            assignment_id=item.scope.assignment_id,
            scope_version=item.scope.scope_version,
            objective_id=item.objective.objective_id,
            attempt_id=outcome.attempt_id,
            problem_id=item.problem.problem_id,
            kind=item.problem.kind,
            correct=correct,
            reasoning=reasoning if correct is not None else None,
            translated=outcome.translated,
            helped=outcome.assisted,
            label=item.problem.question,
            session_id=item.session["session_id"],
            misconception=coaching.verified_observation(
                reason=response.reasoning,
                objective_id=item.objective.objective_id,
                permitted_objectives=set(item.source.objective_ids),
                session_id=item.session["session_id"],
                attempt_id=outcome.attempt_id,
            )
            if reasoning is False and not outcome.assisted and not correction
            else None,
            correction_of=request.correction_of,
            family=item.problem.family,
            observed=bool(item.session["observed"]),
            difficulty=item.problem.difficulty,
        )
    return outcome


def attempt(db: sqlite3.Connection, student_id: str, attempt_id: str) -> LessonOutcome:
    row = db.execute(
        "SELECT * FROM school_lesson_attempts WHERE attempt_id=? AND created_at>?",
        (attempt_id, privacy.cutoff(db, student_id).isoformat()),
    ).fetchone()
    if row is None:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    item = activity(db, student_id, row["exercise_id"], active=False)
    check_balance(db, student_id, item.scope.assignment_id)
    if not security.settings(db, student_id).progress and (
        item.session["finished"]
        or repo.current(db, item.session["session_id"])["exercise_id"] != row["exercise_id"]
    ):
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    return LessonOutcome.model_validate_json(row["outcome"])


def work(db: sqlite3.Connection, student_id: str, attempt_id: str) -> AttemptWork:
    result = attempt(db, student_id, attempt_id)
    item = activity(db, student_id, result.exercise_id, active=False)
    prefs = security.settings(db, student_id)
    raw = db.execute(
        "SELECT response FROM school_lesson_attempts WHERE attempt_id=?", (attempt_id,)
    ).fetchone()
    return AttemptWork(
        answer=_response(LessonAnswer.model_validate_json(raw[0]), prefs.reasoning),
        outcome=result,
        question=item.problem.question,
        printed_page=item.source.printed,
    )


def _last(db: sqlite3.Connection, exercise_id: str) -> LessonOutcome | None:
    row = db.execute(
        "SELECT outcome FROM school_lesson_attempts WHERE exercise_id=? ORDER BY rowid DESC LIMIT 1",
        (exercise_id,),
    ).fetchone()
    return LessonOutcome.model_validate_json(row["outcome"]) if row else None


def next_source(item: Activity) -> ScopedSource:
    allowed = [
        source
        for source in item.scope.sources
        if item.objective.objective_id in source.objective_ids
    ]
    return allowed[(item.exercise["position"] + 1) % len(allowed)]


def next_kind(db: sqlite3.Connection, item: Activity) -> ProblemKind:
    latest = _last(db, item.exercise["exercise_id"])
    if not latest or latest.correct is None:
        raise SchoolError("ANSWER_REQUIRED", 422)
    plan = json.loads(item.session["plan"])
    position = item.exercise["position"] + 1
    if position >= len(plan):
        raise SchoolError("LESSON_COMPLETED", 409)
    return plan[position]


def advance(
    db: sqlite3.Connection, student_id: str, session_id: str, exercise_id: str
) -> LessonView:
    item = activity(db, student_id, exercise_id)
    if item.session["session_id"] != session_id:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    kind = next_kind(db, item)
    problem = _choose(db, item.session, item.objective, kind)
    move(db, item, problem)
    return view(db, student_id, session_id)


def move(db: sqlite3.Connection, item: Activity, problem: Problem) -> None:
    student_id = item.scope.student_id
    repo.insert_exercise(
        db, item.session["session_id"], item.exercise["position"] + 1, problem, next_source(item)
    )
    if not security.settings(db, student_id).progress:
        clear_progress(db, student_id)


def finish(db: sqlite3.Connection, student_id: str, session_id: str) -> LessonView:
    # A learner can still stop a revoked check without opening another exercise.
    current = view(db, student_id, session_id, closing=True)
    learning_time.end_practice(db, student_id, current.assignment_id)
    db.execute(
        "UPDATE school_lesson_sessions SET paused=1, finished=finished OR ? WHERE session_id=?",
        (int(current.completed == current.total), session_id),
    )
    if not security.settings(db, student_id).progress:
        clear_progress(db, student_id)
    return view(db, student_id, session_id)
