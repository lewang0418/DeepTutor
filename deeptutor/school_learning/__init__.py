"""Learner-facing School Learning contracts."""

from pydantic import BaseModel


class SchoolToday(BaseModel):
    """The first release of Today has no published assignments."""

    assignments: list[str]
