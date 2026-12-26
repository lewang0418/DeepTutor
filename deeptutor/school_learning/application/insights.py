"""Rebuild one child's family report from current approved evidence in a read transaction."""

from sqlite3 import Connection

from deeptutor.school_learning import security
from deeptutor.school_learning.application import assignment_service, mastery
from deeptutor.school_learning.contracts.insights import (
    SchoolInsights,
    SchoolObservation,
    SchoolSourceReference,
)
from deeptutor.school_learning.domain.misconception import unit_fraction_observation
from deeptutor.school_learning.storage import database


def report(db: Connection, parent_id: str, student_id: str) -> SchoolInsights:
    security.require_parent(db, parent_id, student_id, "view_reports")
    scopes = assignment_service.assigned_scopes(db, student_id)
    history = mastery.permitted_history(db, student_id, scopes)
    progress = mastery.project(db, student_id, scopes, history)
    observations = []
    moment = database.now()
    for scope in scopes:
        for goal in scope.objectives:
            if goal.concept != "unit_comparison":
                continue
            observed = unit_fraction_observation(
                history[goal.objective_id],
                student_id=student_id,
                objective_id=goal.objective_id,
                now=moment,
            )
            if observed is not None:
                observations.append(
                    SchoolObservation(
                        kind="larger_denominator",
                        assignment_id=scope.assignment_id,
                        objective_id=goal.objective_id,
                        goal=goal.goal,
                        occurrences=observed.occurrences,
                        corrected_at=observed.corrected_at,
                    )
                )

    # The host guardian link can change outside the school database transaction.
    security.require_parent(db, parent_id, student_id, "view_reports")
    child = security.child(db, parent_id, student_id)
    can_edit = "assign_materials" in child.permissions
    sources = []
    if can_edit:
        security.require_parent(db, parent_id, student_id, "assign_materials")
        # Multiple verified regions can share one original textbook page.
        linked: set[tuple[str, str, str]] = set()
        for scope in scopes:
            for goal in scope.objectives:
                for source in scope.sources:
                    key = (goal.objective_id, scope.book_id, source.page_id)
                    if goal.objective_id in source.objective_ids and key not in linked:
                        linked.add(key)
                        sources.append(
                            SchoolSourceReference(
                                objective_id=goal.objective_id,
                                book_id=scope.book_id,
                                page_id=source.page_id,
                                revision=source.revision,
                                printed=source.printed,
                            )
                        )
    return SchoolInsights(
        student_id=student_id,
        name=child.name,
        progress=progress,
        observations=observations,
        sources=sources,
        can_edit=can_edit,
        can_observe=progress.recording and "manage_student_data" in child.permissions,
    )
