"""Private event journal adapter. Only approved fragment identifiers cross the coordinator."""

from datetime import timedelta
import sqlite3
from typing import Any

from ..errors import SchoolError
from . import database


def turn(db: sqlite3.Connection, turn_id: str) -> sqlite3.Row:
    row = db.execute("SELECT * FROM school_help_turns WHERE turn_id=?", (turn_id,)).fetchone()
    if row is None:
        raise SchoolError("RESOURCE_NOT_FOUND", 404)
    return row


def available(db: sqlite3.Connection, exercise_id: str, action: str) -> bool:
    row = db.execute(
        """SELECT SUM(dispatches) AS calls, MAX(status='uncertain') AS uncertain
           FROM school_help_turns WHERE exercise_id=? AND action=?""",
        (exercise_id, action),
    ).fetchone()
    limit = 2 if action == "generate" else 1
    return not row["uncertain"] and (row["calls"] or 0) < limit


def _append(db: sqlite3.Connection, turn_id: str, seq: int, fragment: str) -> None:
    db.execute(
        "INSERT INTO school_help_events(turn_id,seq,fragment,created_at) VALUES (?,?,?,?)",
        (turn_id, seq, fragment, database.now().isoformat()),
    )


def stop(db: sqlite3.Connection, turn_id: str, *, uncertain: bool = False) -> None:
    """Fail closed on a dead worker. An unconfirmed provider call cannot be reissued."""
    result = db.execute(
        "UPDATE school_help_turns SET status=? WHERE turn_id=? AND status='running'",
        ("uncertain" if uncertain else "failed", turn_id),
    )
    if result.rowcount:
        seq = db.execute(
            "SELECT COALESCE(MAX(seq),0) FROM school_help_events WHERE turn_id=?", (turn_id,)
        ).fetchone()[0]
        _append(db, turn_id, seq + 1, "error")
        _append(db, turn_id, seq + 2, "failed")


def expire(db: sqlite3.Connection, exercise_id: str) -> None:
    deadline = (database.now() - timedelta(seconds=40)).isoformat()
    for row in db.execute(
        "SELECT * FROM school_help_turns WHERE exercise_id=? AND status='running' AND created_at<?",
        (exercise_id, deadline),
    ):
        stop(db, row["turn_id"], uncertain=bool(row["dispatches"]))


class SchoolEvents:
    """The append and replay subset of TurnRepository used by TurnEventJournal."""

    async def append_events(
        self, turn_id: str, events: list[dict[str, Any]], *, fencing_token: int
    ) -> None:
        with database.transaction() as db:
            row = turn(db, turn_id)
            if row["fencing_token"] != fencing_token or row["status"] != "running":
                raise SchoolError("TURN_CLOSED")
            for event in events:
                fragment = event["metadata"]["fragment"]
                _append(db, turn_id, event["seq"], fragment)
                if fragment == "done":
                    db.execute(
                        "UPDATE school_help_turns SET status='completed' WHERE turn_id=?",
                        (turn_id,),
                    )

    async def get_events(self, turn_id: str, after_seq: int = 0) -> list[dict[str, Any]]:
        with database.transaction(write=False) as db:
            return [
                {"turn_id": turn_id, "seq": row["seq"], "metadata": {"fragment": row["fragment"]}}
                for row in db.execute(
                    "SELECT seq,fragment FROM school_help_events WHERE turn_id=? AND seq>? ORDER BY seq",
                    (turn_id, after_seq),
                )
            ]
