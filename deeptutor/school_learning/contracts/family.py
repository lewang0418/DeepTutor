"""Private school resources returned to an authorised household."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SchoolAccount(BaseModel):
    user_id: str
    name: str
    learner: bool
    parent: bool


class SchoolChild(BaseModel):
    student_id: str
    name: str
    permissions: list[str]


class SchoolAuthority(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    enabled: bool


class SchoolPortal(BaseModel):
    user_id: str
    portal: str
    revision: str


class SchoolLinkChange(BaseModel):
    model_config = ConfigDict(extra="forbid")
    permissions: list[str]


class SchoolLink(SchoolLinkChange):
    parent_id: str
    student_id: str


class SchoolPreferences(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)
    age: int = Field(ge=6, le=15)
    grade: Literal[4]
    language: Literal["fi"]
    english: bool
    daily_minutes: int | None = Field(ge=1, le=240)
    objective: str = Field(min_length=1, max_length=160)
    diagram: bool = False


class CollectionPolicy(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    progress: bool
    reasoning: bool
    suggestions: bool
    retention_days: int = Field(ge=1, le=3650)


class Settings(SchoolPreferences, CollectionPolicy):
    """Effective school-only configuration. Never derived from the editable user profile."""


Purpose = Literal[
    "recognition", "embeddings", "generation", "evaluation", "tutoring", "translation"
]


class ProcessingChoice(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    purpose: Purpose
    provider: str | None
    enabled: bool
    approval_token: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")


class ProcessingNotice(ProcessingChoice):
    categories: list[str]
    retention_days: int | None = None
    deletion: Literal["contact_provider"] = "contact_provider"


class SchoolEvent(BaseModel):
    event_id: str
    category: str
    value: str
    occurred_at: str


class DailyPreference(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    daily_minutes: int | None = Field(ge=1, le=240)


class SchoolCorrection(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    age: int = Field(ge=6, le=15)


class SchoolRemoval(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    previous: str | None


class RemovalStatus(SchoolRemoval):
    pending: bool


class SchoolData(RemovalStatus):
    preferences: SchoolPreferences | None
    events: list[SchoolEvent]
