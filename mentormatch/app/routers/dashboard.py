"""Insights dashboard — the platform's core differentiator."""
from datetime import timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(tags=["dashboard"])


def _as_utc(dt):
    """SQLite drops tzinfo; treat naive timestamps as UTC for subtraction."""
    if dt is not None and dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


@router.get("/dashboard/stats", response_model=schemas.DashboardStats)
def stats(db: Session = Depends(get_db)):
    total_students = (
        db.query(models.User)
        .filter(models.User.role == models.ROLE_STUDENT)
        .count()
    )
    total_mentors = (
        db.query(models.User)
        .filter(models.User.role == models.ROLE_MENTOR)
        .count()
    )

    accepted = (
        db.query(models.MatchRequest)
        .filter(models.MatchRequest.status == models.STATUS_ACCEPTED)
        .all()
    )
    matched_student_ids = {r.student_id for r in accepted}
    active_mentor_ids = {r.mentor_id for r in accepted}

    students_matched = len(matched_student_ids)
    match_rate = (
        round(students_matched / total_students, 4) if total_students else 0.0
    )
    unmatched_mentors = total_mentors - len(active_mentor_ids)
    mentor_utilisation = (
        round(len(active_mentor_ids) / total_mentors, 4) if total_mentors else 0.0
    )

    responded = (
        db.query(models.MatchRequest)
        .filter(models.MatchRequest.responded_at.isnot(None))
        .all()
    )
    avg_response_time_hours = None
    if responded:
        total_hours = sum(
            (_as_utc(r.responded_at) - _as_utc(r.created_at)).total_seconds() / 3600
            for r in responded
        )
        avg_response_time_hours = round(total_hours / len(responded), 4)

    return schemas.DashboardStats(
        total_students=total_students,
        total_mentors=total_mentors,
        students_matched=students_matched,
        match_rate=match_rate,
        unmatched_mentors=unmatched_mentors,
        mentor_utilisation=mentor_utilisation,
        avg_response_time_hours=avg_response_time_hours,
    )
