"""Mentor matching logic.

Deterministic, explainable scoring. A student is matched to mentors mainly by
field/expertise overlap, with availability and spare capacity as tie-breakers.
"""
from typing import List, Tuple

from sqlalchemy.orm import Session

from app import models

# Scoring weights
EXACT_FIELD_WEIGHT = 10.0
WORD_OVERLAP_WEIGHT = 3.0
AVAILABILITY_WEIGHT = 0.1  # per hour, capped
AVAILABILITY_CAP = 20
HEADROOM_WEIGHT = 0.5  # per free student slot


def _words(text: str) -> set:
    return {w for w in text.lower().replace("/", " ").split() if w}


def score_mentor(
    student_field: str,
    mentor_expertise: str,
    availability_hours: int,
    active_count: int,
    capacity: int,
) -> float:
    """Score a mentor for a student. Higher is a better match."""
    field = (student_field or "").strip().lower()
    expertise = (mentor_expertise or "").strip().lower()

    if field and expertise and field == expertise:
        field_score = EXACT_FIELD_WEIGHT
    else:
        shared = _words(student_field) & _words(mentor_expertise)
        field_score = WORD_OVERLAP_WEIGHT * len(shared)

    availability_score = min(availability_hours, AVAILABILITY_CAP) * AVAILABILITY_WEIGHT
    headroom_score = max(capacity - active_count, 0) * HEADROOM_WEIGHT
    return round(field_score + availability_score + headroom_score, 4)


def is_eligible(availability_hours: int, active_count: int, capacity: int) -> bool:
    """A mentor can take a new student only with availability and spare capacity."""
    return availability_hours > 0 and active_count < capacity


def active_student_count(db: Session, mentor_id: int) -> int:
    """Number of accepted requests a mentor currently holds."""
    return (
        db.query(models.MatchRequest)
        .filter(
            models.MatchRequest.mentor_id == mentor_id,
            models.MatchRequest.status == models.STATUS_ACCEPTED,
        )
        .count()
    )


def suggest_mentors(
    db: Session, student: models.User
) -> List[Tuple[models.User, float]]:
    """Return eligible mentors ranked by score (best first).

    Excludes mentors the student already has a pending/accepted request with.
    """
    student_field = student.student_profile.field if student.student_profile else ""

    # Mentors the student already engaged (pending or accepted) are hidden.
    engaged_ids = {
        r.mentor_id
        for r in db.query(models.MatchRequest)
        .filter(
            models.MatchRequest.student_id == student.id,
            models.MatchRequest.status.in_(
                [models.STATUS_PENDING, models.STATUS_ACCEPTED]
            ),
        )
        .all()
    }

    mentors = (
        db.query(models.User).filter(models.User.role == models.ROLE_MENTOR).all()
    )

    scored: List[Tuple[models.User, float]] = []
    for mentor in mentors:
        if mentor.id in engaged_ids:
            continue
        profile = mentor.mentor_profile
        if profile is None:
            continue
        active = active_student_count(db, mentor.id)
        if not is_eligible(profile.availability_hours, active, profile.capacity):
            continue
        score = score_mentor(
            student_field=student_field,
            mentor_expertise=profile.expertise,
            availability_hours=profile.availability_hours,
            active_count=active,
            capacity=profile.capacity,
        )
        scored.append((mentor, score))

    scored.sort(key=lambda pair: pair[1], reverse=True)
    return scored
