"""Private assessment projections. Raw answers and provider details never appear here."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from deeptutor.school_learning.domain.evidence import TeachingFlag, TeachingRecord
from deeptutor.school_learning.domain.mastery import ReviewKind, SchoolMastery


class SchoolTeachingMatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    attempt_id: str = Field(min_length=1, max_length=128)
    teaching: TeachingFlag


class SchoolObservationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    enabled: bool


class ObservationAssignment(BaseModel):
    assignment_id: str
    book: str
    deadline: date
    objectives: list[str]
    pending: bool


class ObservedResponse(BaseModel):
    attempt_id: str
    label: str
    teaching: TeachingRecord | None


class SchoolEvaluation(BaseModel):
    assignments: list[ObservationAssignment]
    responses: list[ObservedResponse]


class SchoolObjectiveProgress(BaseModel):
    objective_id: str
    goal: str
    target: int
    mastery: SchoolMastery
    needs_practice: bool


class SchoolAssignmentProgress(BaseModel):
    assignment_id: str
    title: str
    deadline: date
    completed: int
    total: int
    last_activity: datetime | None
    blocked: bool
    objectives: list[SchoolObjectiveProgress]
    assessed: int
    untested: list[str]
    target_met: bool


class SchoolProgress(BaseModel):
    recording: bool
    assignments: list[SchoolAssignmentProgress]


class SchoolReview(BaseModel):
    assignment_id: str
    objective_id: str
    goal: str
    kind: ReviewKind
    blocked: bool


class SchoolReviewQueue(BaseModel):
    recording: bool
    reviews: list[SchoolReview]
