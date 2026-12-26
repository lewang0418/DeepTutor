"""Parent-only summaries expose approved source references and observed reasoning."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from deeptutor.school_learning.contracts.mastery import SchoolProgress


class SchoolSourceReference(BaseModel):
    objective_id: str
    book_id: str
    page_id: str
    revision: int
    printed: int


class SchoolObservation(BaseModel):
    kind: Literal["larger_denominator"]
    assignment_id: str
    objective_id: str
    goal: str
    occurrences: list[datetime]
    corrected_at: datetime | None


class SchoolInsights(BaseModel):
    student_id: str
    name: str
    progress: SchoolProgress
    observations: list[SchoolObservation]
    sources: list[SchoolSourceReference]
    can_edit: bool
    can_observe: bool
