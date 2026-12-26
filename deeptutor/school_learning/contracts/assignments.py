"""Public school assignment contracts."""

from datetime import date
import re
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from deeptutor.school_learning.contracts.textbooks import Printed

Concept = Literal["unit_comparison", "equivalence"]
Mode = Literal["strict", "flexible", "limited"]
AssignmentField = Literal["selection", "goals", "deadline", "target", "policy", "english"]


class AssignmentObjective(BaseModel):
    objective_id: str
    goal: str
    concept: Concept
    target: int
    recall_days: Literal[2, 3]


class ScopedSource(BaseModel):
    page_id: str
    revision: int
    printed: int
    section: str
    text: str
    objective_ids: list[str]


class AssignmentScope(BaseModel):
    student_id: str
    assignment_id: str
    scope_version: int
    book_id: str
    book_title: str
    deadline: date
    english: bool
    objectives: list[AssignmentObjective]
    sources: list[ScopedSource]


class TimeBalance(BaseModel):
    mode: Mode
    remaining_seconds: int | None
    used_seconds: int
    allowance_seconds: int
    can_continue: bool
    stopped: bool
    extension_seconds: int


class _Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


Id = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]{1,128}$")]
Positive = Annotated[int, Field(strict=True, ge=1)]
Level = Annotated[int, Field(strict=True, ge=1, le=5)]
Seconds = Annotated[int, Field(strict=True, ge=60, le=14400, multiple_of=60)]
Status = Literal["draft", "published"]


class TimePolicy(_Input):
    mode: Mode
    allowance_seconds: Seconds
    extension_seconds: int = Field(default=0, strict=True, ge=0, le=14400, multiple_of=60)

    @model_validator(mode="after")
    def enforce_mode(self) -> "TimePolicy":
        if self.mode != "limited":
            self.extension_seconds = 0
        elif self.extension_seconds <= 0:
            raise ValueError("Limited mode requires a positive extension")
        return self


class ScopeVersion(_Input):
    scope_version: Positive


class Activity(ScopeVersion):
    device_id: Id
    active: bool = Field(strict=True)


class PrintedRange(_Input):
    start: Printed
    end: Printed

    @model_validator(mode="after")
    def ordered(self) -> "PrintedRange":
        if self.end < self.start or self.end - self.start >= 1000:
            raise ValueError("Invalid printed page range")
        return self


class RegionRef(_Input):
    page_id: Id
    revision: Positive
    index: int = Field(strict=True, ge=0, le=11)


class AssignmentSelection(_Input):
    whole: bool = Field(default=False, strict=True)
    chapters: list[Annotated[str, Field(min_length=1, max_length=120)]] = Field(
        default_factory=list, max_length=200
    )
    regions: list[RegionRef] = Field(default_factory=list, max_length=5000)
    pages: list[Printed] = Field(default_factory=list, max_length=1000)
    ranges: list[PrintedRange] = Field(default_factory=list, max_length=100)


class AssignmentGoal(_Input):
    concept: Concept
    goal: str = Field(min_length=1, max_length=180)


class AssignmentPlan(_Input):
    selection: AssignmentSelection
    goals: list[AssignmentGoal] = Field(default_factory=list, max_length=2)
    target: Level | None = None
    recall_days: Literal[2, 3] = 2
    deadline: date | None = None
    english: bool = Field(default=False, strict=True)
    policy: TimePolicy | None = None

    @field_validator("deadline", mode="before")
    @classmethod
    def calendar_day(cls, value: object) -> object:
        if (
            value is not None
            and type(value) is not date
            and (not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value))
        ):
            raise ValueError("Use a local calendar date")
        return value


class NewAssignment(_Input):
    request_id: Id
    book_id: Id
    plan: AssignmentPlan


class AssignmentVersion(_Input):
    version: Positive


class EditAssignment(AssignmentVersion):
    plan: AssignmentPlan


class ReviewAssignment(AssignmentVersion):
    selection: AssignmentSelection | None = None


class ConfirmAssignment(AssignmentVersion):
    preview_id: Id


class AssignmentIssue(BaseModel):
    field: AssignmentField
    code: Literal[
        "empty",
        "missing",
        "pending",
        "source_changed",
        "invalid_goal",
        "not_covered",
        "required",
        "english_disabled",
        "same_scope",
        "wider_scope",
        "access_changed",
    ]
    printed: int | None = None


class AssignmentReference(BaseModel):
    page_id: str
    revision: int
    printed: int
    sections: list[str]


class AssignmentDetails(BaseModel):
    assignment_id: str
    student_id: str
    book_id: str
    book_title: str
    version: int
    scope_version: int
    status: Status
    plan: AssignmentPlan
    references: list[AssignmentReference]
    issues: list[AssignmentIssue]
    preview_id: str | None = None
    overdue: bool


class AssignmentLibrary(BaseModel):
    daily_minutes: int | None
    english: bool
    goals: list[AssignmentGoal]
    assignments: list[AssignmentDetails]


class AssignmentSummary(BaseModel):
    assignment_id: str
    scope_version: int
    book_title: str
    subject: Literal["mathematics"]
    deadline: date
    overdue: bool
    english: bool
    objectives: list[AssignmentObjective]
    references: list[AssignmentReference]
    balance: TimeBalance


class SchoolToday(BaseModel):
    assignments: list[AssignmentSummary]
