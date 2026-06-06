"""Profile endpoints: view/update own profile, view a mentor."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.deps import get_current_user

router = APIRouter(tags=["profiles"])


def _me_payload(user: models.User) -> schemas.MeOut:
    return schemas.MeOut(
        user=schemas.UserOut.model_validate(user),
        student_profile=(
            schemas.StudentProfileOut.model_validate(user.student_profile)
            if user.student_profile
            else None
        ),
        mentor_profile=(
            schemas.MentorProfileOut.model_validate(user.mentor_profile)
            if user.mentor_profile
            else None
        ),
    )


@router.get("/me", response_model=schemas.MeOut)
def get_me(user: models.User = Depends(get_current_user)):
    return _me_payload(user)


# Fields that live on the role-specific profile, grouped by role.
_STUDENT_FIELDS = {"field", "idea_stage", "help_needed"}
_MENTOR_FIELDS = {"expertise", "industry", "availability_hours", "capacity"}


@router.put("/me", response_model=schemas.MeOut)
def update_me(
    payload: schemas.ProfileUpdate,
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = payload.model_dump(exclude_unset=True)

    if "name" in data:
        user.name = data["name"]

    if user.role == models.ROLE_STUDENT:
        profile = user.student_profile
        allowed = _STUDENT_FIELDS
    else:
        profile = user.mentor_profile
        allowed = _MENTOR_FIELDS

    for key in allowed:
        if key in data:
            setattr(profile, key, data[key])

    db.commit()
    db.refresh(user)
    return _me_payload(user)


@router.get("/mentors/{mentor_id}", response_model=schemas.MentorPublicOut)
def get_mentor(mentor_id: int, db: Session = Depends(get_db)):
    user = db.get(models.User, mentor_id)
    if user is None or user.role != models.ROLE_MENTOR:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Mentor not found"
        )
    profile = user.mentor_profile
    return schemas.MentorPublicOut(
        id=user.id,
        name=user.name,
        expertise=profile.expertise,
        industry=profile.industry,
        availability_hours=profile.availability_hours,
        capacity=profile.capacity,
    )
