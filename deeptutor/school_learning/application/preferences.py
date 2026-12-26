"""Coordinate the three classes of parental control."""

from sqlite3 import Connection

from deeptutor.school_learning import lessons, mastery
from deeptutor.school_learning.contracts.family import CollectionPolicy, SchoolPreferences
from deeptutor.school_learning.errors import SchoolError
from deeptutor.school_learning.security import audit, privacy, require_parent
from deeptutor.school_learning.storage.database import new_id, transaction


def save_preferences(actor: str, student_id: str, body: SchoolPreferences) -> SchoolPreferences:
    with transaction() as db:
        require_parent(db, actor, student_id, "manage_learning_profile")
        if privacy.preferences(db, student_id).daily_minutes != body.daily_minutes:
            require_parent(db, actor, student_id, "manage_learning_time")
        db.execute(
            "UPDATE school_students SET preferences=?, revision=revision+1 WHERE student_id=?",
            (body.model_dump_json(), student_id),
        )
        audit(db, actor, student_id, "edit_preferences")
    return body


def save_controls(actor: str, student_id: str, body: CollectionPolicy) -> CollectionPolicy:
    with transaction() as db:
        require_parent(db, actor, student_id, "manage_data_retention")
        apply_controls(db, student_id, body)
        audit(db, actor, student_id, "edit_collection")
    return body


def apply_controls(
    db: Connection,
    student_id: str,
    body: CollectionPolicy,
    *,
    history: dict[str, str] | None = None,
) -> None:
    previous = privacy.controls(db, student_id)
    old = privacy.limits(db, student_id)
    markers = dict(old)
    if history is not None:
        # A category cleared since this snapshot stays cleared after re-enabling.
        markers.update(history)
    elif body.retention_days > previous.retention_days:
        markers["expiry"] = privacy.cutoff(db, student_id).isoformat()
    if previous != body:
        db.execute(
            "UPDATE school_students SET controls=?,revision=revision+1 WHERE student_id=?",
            (body.model_dump_json(), student_id),
        )
    cleared: set[str] = set()
    for category, enabled, was_enabled in (
        ("diagram", body.suggestions, previous.suggestions),
        ("progress", body.progress, previous.progress),
        ("reasoning", body.reasoning, previous.reasoning),
    ):
        if history is None and not enabled and was_enabled:
            markers[category] = new_id()
        if not enabled or old.get(category) != markers.get(category):
            cleared.add(category)
            db.execute(
                "DELETE FROM school_events WHERE student_id=? AND category=?",
                (student_id, category),
            )
    if markers != old:
        db.executemany(
            """INSERT INTO school_privacy_limits(student_id,category,marker) VALUES (?,?,?)
               ON CONFLICT(student_id,category) DO UPDATE SET marker=excluded.marker""",
            [(student_id, category, value) for category, value in markers.items()],
        )
    if "reasoning" in cleared:
        lessons.clear_reasoning(db, student_id)
        mastery.clear_reasoning(db, student_id)
    if "progress" in cleared:
        lessons.clear_progress(db, student_id)
        mastery.clear_progress(db, student_id)
    privacy.cleanup(db, student_id)


def review_diagram(actor: str, student_id: str, allowed: bool) -> None:
    with transaction() as db:
        require_parent(db, actor, student_id, "manage_learning_profile")
        if not privacy.pending_diagram(db, student_id):
            raise SchoolError("PROPOSAL_CLOSED", 409)
        if allowed:
            data = privacy.preferences(db, student_id)
            data.diagram = True
            db.execute(
                "UPDATE school_students SET preferences=?,revision=revision+1 WHERE student_id=?",
                (data.model_dump_json(), student_id),
            )
        db.execute(
            "DELETE FROM school_events WHERE student_id=? AND event_id='diagram'", (student_id,)
        )
        audit(db, actor, student_id, "accept_diagram" if allowed else "decline_diagram")
