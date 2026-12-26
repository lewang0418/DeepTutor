"""Settle recognition within the lesson transaction, then project only permitted awards."""

from collections import defaultdict
from datetime import datetime
from sqlite3 import Connection

from deeptutor.school_learning import security
from deeptutor.school_learning.application import assignment_service
from deeptutor.school_learning.contracts.rewards import SchoolAchievement, SchoolAchievements
from deeptutor.school_learning.domain.evidence import Evidence
from deeptutor.school_learning.domain.rewards import qualifying, recall_feedback
from deeptutor.school_learning.security import privacy
from deeptutor.school_learning.storage import database, evidence
from deeptutor.school_learning.storage import rewards as ledger


def reconcile(
    db: Connection,
    history: list[Evidence],
    *,
    submitted: Evidence | None = None,
    recall_days: int = 2,
) -> list[str]:
    """A later parent match updates permanent awards without replaying learner feedback."""
    if not history:
        return []
    scope = history[0]
    new = ledger.reconcile(
        db,
        scope.student_id,
        scope.objective_id,
        qualifying(history),
        {item.attempt_id for item in history},
        privacy.cutoff(db, scope.student_id),
    )
    if not submitted:
        return []
    events: list[str] = [award.kind for award in new if award.attempt_id == submitted.attempt_id]
    message = recall_feedback(history, submitted, recall_days)
    if message:
        events.append(message)
    return events


def retain(db: Connection, student_id: str, before: datetime) -> None:
    """Preserve already earned awards when another valid proof survives cleanup."""
    expiring = {
        key: saved for key, saved in ledger.earned(db, student_id, before).items() if saved.expiring
    }
    if not expiring:
        return
    retained: dict[tuple[str, int, str], list[Evidence]] = defaultdict(list)
    now = database.now()
    for fact in evidence.history(db, student_id, before):
        if fact.assessed_at <= now:
            retained[(fact.assignment_id, fact.scope_version, fact.objective_id)].append(fact)
    for (objective_id, kind), saved in expiring.items():
        events = retained[(saved.assignment_id, saved.scope_version, objective_id)]
        replacement = qualifying(events).get(kind)
        if replacement:
            # Update the existing row before the foreign-key cascade. Never
            # create an award or announce a new celebration during maintenance.
            ledger.relink(db, student_id, objective_id, replacement)


def achievements(db: Connection, student_id: str) -> SchoolAchievements:
    from deeptutor.school_learning.application.mastery import permitted_history

    security.require_student(db, student_id)
    if not security.settings(db, student_id).progress:
        return SchoolAchievements(recording=False, total_xp=0, awards=[])
    scopes = assignment_service.assigned_scopes(db, student_id)
    histories = permitted_history(db, student_id, scopes)
    stored = ledger.earned(db, student_id, privacy.cutoff(db, student_id))
    visible = []
    for scope in scopes:
        for goal in scope.objectives:
            history = histories[goal.objective_id]
            # Expiry and a withdrawn source take effect before physical cleanup runs.
            for kind, award in qualifying(history).items():
                saved = stored.get((goal.objective_id, kind))
                if (
                    not saved
                    or saved.assignment_id != scope.assignment_id
                    or saved.scope_version != scope.scope_version
                    or (saved.award != award and not saved.expiring)
                ):
                    continue
                fact = next(row for row in history if row.attempt_id == award.attempt_id)
                visible.append(
                    SchoolAchievement(
                        objective_id=goal.objective_id,
                        goal=goal.goal,
                        kind=kind,
                        xp=award.xp,
                        earned_at=fact.assessed_at,
                    )
                )
    visible.sort(key=lambda award: award.earned_at, reverse=True)
    return SchoolAchievements(
        recording=True, total_xp=sum(item.xp for item in visible), awards=visible
    )
