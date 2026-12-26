"""Boundary values. Coordinates are thousandths of the upright page image."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class _Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class SchoolBookInput(_Input):
    student_id: str = Field(min_length=1, max_length=128)
    title: str = Field(min_length=1, max_length=150)
    edition: str = Field(default="", max_length=80)
    grade: Literal[4]
    subject: Literal["mathematics"]


class SchoolBook(SchoolBookInput):
    book_id: str
    verified_count: int
    page_count: int


Printed = Annotated[int, Field(ge=1, le=9999, strict=True)]
Coordinate = Annotated[int, Field(ge=0, le=1000, strict=True)]
Concept = Literal["unit_comparison", "equivalence"]
Box = tuple[Coordinate, Coordinate, Coordinate, Coordinate]


class SchoolExpectedPages(_Input):
    printed: list[Printed] = Field(max_length=1000)


class SchoolRegion(_Input):
    section: str = Field(max_length=120)
    text: str = Field(max_length=12000)
    box: Box
    concepts: list[Concept] = Field(max_length=2)

    @model_validator(mode="after")
    def valid_region(self) -> "SchoolRegion":
        left, top, right, bottom = self.box
        if left >= right or top >= bottom or len(set(self.concepts)) != len(self.concepts):
            raise ValueError("Invalid source region")
        return self


class SchoolPageIssue(_Input):
    code: Literal[
        "recognition_needed",
        "uncertain",
        "blur",
        "crop",
        "denominator",
        "printed",
        "provider",
        "duplicate_image",
        "duplicate_number",
    ]
    box: Box

    @model_validator(mode="after")
    def valid_bounds(self) -> "SchoolPageIssue":
        left, top, right, bottom = self.box
        if left >= right or top >= bottom:
            raise ValueError("Invalid issue bounds")
        return self


class SchoolPageContent(_Input):
    printed: Printed | None
    chapter: str = Field(max_length=120)
    regions: list[SchoolRegion] = Field(min_length=1, max_length=12)
    exercises: str = Field(max_length=2000)
    visuals: str = Field(max_length=2000)
    issues: list[SchoolPageIssue] = Field(max_length=30)


class SchoolPageRevision(_Input):
    revision: int = Field(strict=True, gt=0)


class SchoolPageEdit(SchoolPageRevision):
    content: SchoolPageContent


class SchoolPage(BaseModel):
    page_id: str
    book_id: str
    revision: int
    locator: int
    file_type: Literal["image", "pdf"]
    verified: bool
    content: SchoolPageContent
    conflicts: list[SchoolPageIssue]


class SchoolImport(BaseModel):
    import_id: str
    item_id: str
    status: Literal["queued", "working", "retry", "review", "failed", "cancelled", "reconcile"]
    attempts: int
    error: str | None


class SchoolBookReview(BaseModel):
    book: SchoolBook
    pages: list[SchoolPage]
    imports: list[SchoolImport]
    expected: list[int]
    missing: list[int]


class SchoolBatchItem(_Input):
    batch_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,80}$")
    item_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,80}$")
    position: int = Field(ge=0, le=399)
    replace_id: str | None = Field(default=None, max_length=64)
    replace_revision: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def revision_for_retake(self) -> "SchoolBatchItem":
        if (self.replace_id is None) != (self.replace_revision is None):
            raise ValueError("A retake requires a page and revision")
        return self
