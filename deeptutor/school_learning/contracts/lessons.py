"""Private school lesson requests and public projections. Never expose a teacher key."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .assignments import TimeBalance

LessonKind = Literal["normal", "practice", "early", "teach_back", "delayed"]
ProblemKind = Literal[
    "recall", "explain", "familiar", "unfamiliar", "teach_back", "early", "delayed", "error_puzzle"
]
Level = Literal["standard", "simpler"]
NextStep = Literal["simpler", "return", "fresh"]
OpaqueId = Annotated[str, Field(min_length=1, max_length=100, pattern=r"^[a-zA-Z0-9_-]+$")]
Coordinate = Annotated[float, Field(strict=True, ge=0, le=1, allow_inf_nan=False)]
Stroke = Annotated[list[tuple[Coordinate, Coordinate]], Field(min_length=1, max_length=1024)]


class InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class LessonStart(InputModel):
    objective_id: OpaqueId | None = None
    kind: LessonKind = "normal"


class StripModel(InputModel):
    left_parts: int = Field(strict=True, ge=2, le=12)
    right_parts: int = Field(strict=True, ge=2, le=12)
    left_shaded: int = Field(strict=True, ge=0, le=12)
    right_shaded: int = Field(strict=True, ge=0, le=12)
    wholes: Literal["equal", "unknown"]

    @model_validator(mode="after")
    def valid_parts(self) -> "StripModel":
        if self.left_shaded > self.left_parts or self.right_shaded > self.right_parts:
            raise ValueError("Invalid fraction model")
        return self


class LessonAnswer(InputModel):
    answer: str = Field(default="", max_length=240)
    reasoning: str = Field(default="", max_length=800)
    strokes: list[Stroke] = Field(default_factory=list, max_length=128)
    model: StripModel | None = None

    @model_validator(mode="after")
    def bounded(self) -> "LessonAnswer":
        if sum(map(len, self.strokes)) > 8192:
            raise ValueError("Too many drawing points")
        return self


class LessonAdvance(InputModel):
    exercise_id: OpaqueId


class LessonDraft(LessonAdvance):
    revision: int = Field(strict=True, ge=0)
    response: LessonAnswer


class LessonSubmission(InputModel):
    submission_id: OpaqueId
    revision: int = Field(strict=True, ge=0)
    response: LessonAnswer
    correction_of: OpaqueId | None = None


class LessonOutcome(BaseModel):
    attempt_id: str
    exercise_id: str
    correct: bool | None
    reasoning: bool | None
    feedback: str
    assisted: bool
    translated: bool
    correction_of: str | None
    events: list[str]
    revision: int
    next_step: NextStep | None = None
    total: int | None = None


class LessonTask(BaseModel):
    exercise_id: str
    page_id: str
    printed_page: int
    question: str
    english: str | None
    options: list[str]
    reason_required: bool
    puzzle: bool
    simpler: bool
    translated: bool
    help_available: bool
    generation_available: bool
    first_attempt_id: str | None = None


LessonState = Literal["active", "summary", "completed", "limit"]


class LessonView(BaseModel):
    session_id: str
    assignment_id: str
    scope_version: int
    objective_id: str
    objective: str
    completed: int
    total: int
    status: LessonState
    exercise: LessonTask | None
    draft: LessonDraft | None
    last_result: LessonOutcome | None
    results: list[LessonOutcome]
    balance: TimeBalance
    save_reasoning: bool
    save_progress: bool = True
    help_turn: str | None


class AttemptWork(BaseModel):
    answer: LessonAnswer
    outcome: LessonOutcome
    question: str
    printed_page: int


class LessonStatus(BaseModel):
    objective_id: str
    objective: str
    status: Literal["new", "ongoing", "completed", "limit"]
    session_id: str | None
    completed: int
    total: int
    scope_version: int
    can_continue: bool
