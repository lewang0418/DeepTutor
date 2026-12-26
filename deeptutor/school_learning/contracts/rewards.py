"""Only the learner's earned objective and reason are returned to the browser."""

from datetime import datetime

from pydantic import BaseModel

from deeptutor.school_learning.domain.rewards import AwardKind


class SchoolAchievement(BaseModel):
    objective_id: str
    goal: str
    kind: AwardKind
    xp: int
    earned_at: datetime


class SchoolAchievements(BaseModel):
    recording: bool
    total_xp: int
    awards: list[SchoolAchievement]
