"""Private school exercises, attempts, drawings and replay."""

from datetime import datetime
import sqlite3

_OWN = """SELECT exercise_id FROM school_exercises JOIN school_lesson_sessions USING(session_id)
          WHERE student_id=?"""


def retire(db: sqlite3.Connection, student_id: str, before: datetime) -> None:
    """Expire individual records without dropping newer work in a long-running lesson."""
    cutoff = before.isoformat()
    db.execute(
        "DELETE FROM school_lesson_sessions WHERE student_id=? AND updated_at<=?",
        (student_id, cutoff),
    )
    db.execute(
        f"DELETE FROM school_exercises WHERE exercise_id IN ({_OWN}) AND updated_at<=?",
        (student_id, cutoff),
    )
    db.execute(
        f"DELETE FROM school_lesson_attempts WHERE exercise_id IN ({_OWN}) AND created_at<=?",
        (student_id, cutoff),
    )
    db.execute(
        f"DELETE FROM school_help_turns WHERE exercise_id IN ({_OWN}) AND created_at<=?",
        (student_id, cutoff),
    )


def clear_reasoning(db: sqlite3.Connection, student_id: str) -> None:
    """Remove written and drawn reasoning, keeping the recorded answer and verdict."""
    db.execute(
        f"""UPDATE school_exercises SET draft=json_remove(draft,'$.reasoning','$.model','$.strokes')
            WHERE exercise_id IN ({_OWN})""",
        (student_id,),
    )
    db.execute(
        f"""UPDATE school_lesson_attempts SET response=json_remove(response,'$.reasoning','$.model','$.strokes')
            WHERE exercise_id IN ({_OWN})""",
        (student_id,),
    )


def clear_progress(db: sqlite3.Connection, student_id: str) -> None:
    """Keep the current task and position for continuity, never a separate activity history."""
    db.execute("UPDATE school_lesson_sessions SET observed=0 WHERE student_id=?", (student_id,))
    db.execute(
        """DELETE FROM school_exercises WHERE exercise_id IN (
            SELECT e.exercise_id FROM school_exercises e JOIN school_lesson_sessions s USING(session_id)
            WHERE s.student_id=? AND NOT EXISTS (
                SELECT 1 FROM school_help_turns t WHERE t.exercise_id=e.exercise_id AND t.status='running'
            ) AND EXISTS (
                SELECT 1 FROM school_exercises n WHERE n.session_id=s.session_id AND n.position>e.position
            )
        )""",
        (student_id,),
    )
    # A completed normal session must still be distinguishable from a new assignment.
    db.execute(
        """UPDATE school_exercises SET draft='{}' WHERE session_id IN (
            SELECT session_id FROM school_lesson_sessions WHERE student_id=? AND finished=1
        )""",
        (student_id,),
    )
    db.execute(
        f"""UPDATE school_lesson_attempts SET response='{{}}'
            WHERE exercise_id IN ({_OWN} AND finished=1)""",
        (student_id,),
    )
    db.execute(
        f"DELETE FROM school_help_turns WHERE exercise_id IN ({_OWN} AND finished=1)",
        (student_id,),
    )
