"""Mentor suggestions and the match-request lifecycle."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import matching, models, schemas
from app.database import get_db
from app.deps import get_current_user, require_mentor, require_student
from app.models import utcnow

router = APIRouter(tags=["requests"])


def _serialize(req: models.MatchRequest) -> schemas.MatchRequestOut:
    """Build a request response enriched with counterpart names/fields."""
    student = req.student
    mentor = req.mentor
    sp = student.student_profile if student else None
    mp = mentor.mentor_profile if mentor else None
    return schemas.MatchRequestOut(
        id=req.id,
        student_id=req.student_id,
        mentor_id=req.mentor_id,
        status=req.status,
        created_at=req.created_at,
        responded_at=req.responded_at,
        student_name=student.name if student else None,
        student_field=sp.field if sp else None,
        student_help_needed=sp.help_needed if sp else None,
        mentor_name=mentor.name if mentor else None,
        mentor_expertise=mp.expertise if mp else None,
    )


@router.get(
    "/students/me/suggestions",
    response_model=list[schemas.MentorSuggestion],
)
def get_suggestions(
    student: models.User = Depends(require_student),
    db: Session = Depends(get_db),
):
    ranked = matching.suggest_mentors(db, student)
    return [
        schemas.MentorSuggestion(
            mentor_id=mentor.id,
            name=mentor.name,
            expertise=mentor.mentor_profile.expertise,
            industry=mentor.mentor_profile.industry,
            availability_hours=mentor.mentor_profile.availability_hours,
            score=score,
        )
        for mentor, score in ranked
    ]


@router.post(
    "/requests",
    response_model=schemas.MatchRequestOut,
    status_code=status.HTTP_201_CREATED,
)
def create_request(
    payload: schemas.CreateRequest,
    student: models.User = Depends(require_student),
    db: Session = Depends(get_db),
):
    mentor = db.get(models.User, payload.mentor_id)
    if mentor is None or mentor.role != models.ROLE_MENTOR:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Mentor not found"
        )

    existing = (
        db.query(models.MatchRequest)
        .filter(
            models.MatchRequest.student_id == student.id,
            models.MatchRequest.mentor_id == mentor.id,
            models.MatchRequest.status.in_(
                [models.STATUS_PENDING, models.STATUS_ACCEPTED]
            ),
        )
        .first()
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already have an active request with this mentor",
        )

    req = models.MatchRequest(student_id=student.id, mentor_id=mentor.id)
    db.add(req)
    db.commit()
    db.refresh(req)
    return _serialize(req)


@router.get("/requests", response_model=list[schemas.MatchRequestOut])
def list_requests(
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(models.MatchRequest)
    if user.role == models.ROLE_STUDENT:
        query = query.filter(models.MatchRequest.student_id == user.id)
    else:
        query = query.filter(models.MatchRequest.mentor_id == user.id)
    rows = query.order_by(models.MatchRequest.created_at.desc()).all()
    return [_serialize(r) for r in rows]


def _respond(
    request_id: int, new_status: str, mentor: models.User, db: Session
) -> models.MatchRequest:
    req = db.get(models.MatchRequest, request_id)
    if req is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Request not found"
        )
    if req.mentor_id != mentor.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This request is not addressed to you",
        )
    if req.status != models.STATUS_PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Request has already been responded to",
        )

    if new_status == models.STATUS_ACCEPTED:
        active = matching.active_student_count(db, mentor.id)
        if active >= mentor.mentor_profile.capacity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You are at capacity",
            )

    req.status = new_status
    req.responded_at = utcnow()
    db.commit()
    db.refresh(req)
    return _serialize(req)


@router.post("/requests/{request_id}/accept", response_model=schemas.MatchRequestOut)
def accept_request(
    request_id: int,
    mentor: models.User = Depends(require_mentor),
    db: Session = Depends(get_db),
):
    return _respond(request_id, models.STATUS_ACCEPTED, mentor, db)


@router.post("/requests/{request_id}/decline", response_model=schemas.MatchRequestOut)
def decline_request(
    request_id: int,
    mentor: models.User = Depends(require_mentor),
    db: Session = Depends(get_db),
):
    return _respond(request_id, models.STATUS_DECLINED, mentor, db)
