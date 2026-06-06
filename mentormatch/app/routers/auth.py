"""Registration and login endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=schemas.UserOut,
    status_code=status.HTTP_201_CREATED,
)
def register(payload: schemas.RegisterRequest, db: Session = Depends(get_db)):
    existing = (
        db.query(models.User).filter(models.User.email == payload.email).first()
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    user = models.User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role=payload.role,
        name=payload.name,
    )
    db.add(user)
    db.flush()  # assign user.id

    if payload.role == models.ROLE_STUDENT:
        db.add(
            models.StudentProfile(
                user_id=user.id,
                field=payload.field,
                idea_stage=payload.idea_stage,
                help_needed=payload.help_needed,
            )
        )
    else:
        db.add(
            models.MentorProfile(
                user_id=user.id,
                expertise=payload.expertise,
                industry=payload.industry,
                availability_hours=payload.availability_hours,
                capacity=payload.capacity,
            )
        )

    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=schemas.Token)
def login(payload: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = (
        db.query(models.User).filter(models.User.email == payload.email).first()
    )
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    token = create_access_token(subject=str(user.id))
    return schemas.Token(access_token=token)
