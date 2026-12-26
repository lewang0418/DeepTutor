"""Guardian-only writes and scoped student-readable settings."""

from fastapi import APIRouter, Depends

from deeptutor.school_learning.application import preferences, student_data
from deeptutor.school_learning.contracts.family import (
    CollectionPolicy,
    DailyPreference,
    ProcessingChoice,
    ProcessingNotice,
    RemovalStatus,
    SchoolAuthority,
    SchoolCorrection,
    SchoolData,
    SchoolPreferences,
    SchoolRemoval,
)
from deeptutor.school_learning.security import audit, privacy, providers, require_parent
from deeptutor.school_learning.storage.database import transaction

from .dependencies import SchoolRoute, learner_id, parent_id

router = APIRouter(route_class=SchoolRoute)


@router.get("/me/preferences")
def my_school_preferences(actor: str = Depends(learner_id)) -> SchoolPreferences:
    with transaction(write=False) as db:
        return privacy.preferences(db, actor)


@router.get("/me/privacy")
def my_school_privacy(actor: str = Depends(learner_id)) -> CollectionPolicy:
    with transaction(write=False) as db:
        return privacy.controls(db, actor)


@router.get("/students/{student_id}/preferences")
def get_school_preferences(student_id: str, actor: str = Depends(parent_id)) -> SchoolPreferences:
    with transaction(write=False) as db:
        require_parent(db, actor, student_id, "manage_learning_profile")
        return privacy.preferences(db, student_id)


@router.put("/students/{student_id}/preferences")
def edit_school_preferences(
    student_id: str, body: SchoolPreferences, actor: str = Depends(parent_id)
) -> SchoolPreferences:
    return preferences.save_preferences(actor, student_id, body)


@router.get("/students/{student_id}/controls")
def get_school_controls(student_id: str, actor: str = Depends(parent_id)) -> CollectionPolicy:
    with transaction(write=False) as db:
        require_parent(db, actor, student_id, "manage_data_retention")
        return privacy.controls(db, student_id)


@router.put("/students/{student_id}/controls")
def edit_school_controls(
    student_id: str, body: CollectionPolicy, actor: str = Depends(parent_id)
) -> CollectionPolicy:
    return preferences.save_controls(actor, student_id, body)


@router.get("/students/{student_id}/diagram")
def suggested_diagram(student_id: str, actor: str = Depends(parent_id)) -> SchoolAuthority:
    with transaction(write=False) as db:
        require_parent(db, actor, student_id, "manage_learning_profile")
        return SchoolAuthority(enabled=privacy.pending_diagram(db, student_id))


@router.put("/students/{student_id}/diagram")
def accept_diagram(
    student_id: str, body: SchoolAuthority, actor: str = Depends(parent_id)
) -> SchoolAuthority:
    preferences.review_diagram(actor, student_id, body.enabled)
    return body


@router.get("/students/{student_id}/processing")
def school_providers(student_id: str, actor: str = Depends(parent_id)) -> list[ProcessingNotice]:
    return providers.notices(actor, student_id)


@router.put("/students/{student_id}/processing")
def configure_school_purpose(
    student_id: str, body: ProcessingChoice, actor: str = Depends(parent_id)
) -> ProcessingChoice:
    return providers.decide(actor, student_id, body)


@router.get("/students/{student_id}/data")
def inspect_school_data(student_id: str, actor: str = Depends(parent_id)) -> SchoolData:
    return student_data.inspect(actor, student_id)


@router.patch("/students/{student_id}/data")
def correct_school_data(
    student_id: str, body: SchoolCorrection, actor: str = Depends(parent_id)
) -> SchoolCorrection:
    return student_data.correct(actor, student_id, body)


@router.delete("/students/{student_id}/data")
def remove_school_data(
    student_id: str, body: SchoolRemoval, actor: str = Depends(parent_id)
) -> RemovalStatus:
    return student_data.remove(actor, student_id, body)


@router.get("/students/{student_id}/daily")
def get_daily_preference(student_id: str, actor: str = Depends(parent_id)) -> DailyPreference:
    with transaction(write=False) as db:
        require_parent(db, actor, student_id, "manage_learning_time")
        return DailyPreference(daily_minutes=privacy.preferences(db, student_id).daily_minutes)


@router.put("/students/{student_id}/daily")
def set_daily_preference(
    student_id: str, body: DailyPreference, actor: str = Depends(parent_id)
) -> DailyPreference:
    with transaction() as db:
        require_parent(db, actor, student_id, "manage_learning_time")
        profile = privacy.preferences(db, student_id)
        profile.daily_minutes = body.daily_minutes
        db.execute(
            "UPDATE school_students SET preferences=?, revision=revision+1 WHERE student_id=?",
            (profile.model_dump_json(), student_id),
        )
        audit(db, actor, student_id, "edit_daily_preference")
    return body
