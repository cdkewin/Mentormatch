"""Populate the database with sample data so the dashboard isn't empty.

Run with:  python -m app.seed          (skips if data already exists)
           python -m app.seed --reset  (wipes and reseeds)

All sample accounts use the password 'pw12345'.
"""
import sys
from datetime import timedelta

from app import models
from app.database import Base, SessionLocal, engine
from app.models import utcnow
from app.security import hash_password

PASSWORD = "pw12345"


def _user(db, email, name, role):
    u = models.User(
        email=email, name=name, role=role, hashed_password=hash_password(PASSWORD)
    )
    db.add(u)
    db.flush()
    return u


def seed(reset: bool = False) -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if reset:
            db.query(models.MatchRequest).delete()
            db.query(models.StudentProfile).delete()
            db.query(models.MentorProfile).delete()
            db.query(models.User).delete()
            db.commit()
        elif db.query(models.User).count() > 0:
            print("Database already has data. Use --reset to wipe and reseed.")
            return

        # --- Mentors ---
        mentors_data = [
            ("ana.pop@corp.ro", "Ana Pop", "Engineering", "SaaS", 6, 3),
            ("radu.ionescu@corp.ro", "Radu Ionescu", "Business", "Retail", 4, 2),
            ("maria.dinu@corp.ro", "Maria Dinu", "Finance", "Banking", 3, 3),
            ("vlad.stan@corp.ro", "Vlad Stan", "Engineering", "Hardware", 2, 2),
            ("ioana.marin@corp.ro", "Ioana Marin", "Marketing", "Agency", 5, 4),
        ]
        mentors = []
        for email, name, expertise, industry, hours, capacity in mentors_data:
            m = _user(db, email, name, models.ROLE_MENTOR)
            db.add(models.MentorProfile(
                user_id=m.id, expertise=expertise, industry=industry,
                availability_hours=hours, capacity=capacity,
            ))
            mentors.append(m)

        # --- Students ---
        students_data = [
            ("dan@uni.ro", "Dan C.", "Engineering", "prototype", "funding contacts"),
            ("elena@uni.ro", "Elena R.", "Business", "idea", "validation"),
            ("george@uni.ro", "George T.", "Engineering", "MVP", "technical advice"),
            ("sara@uni.ro", "Sara M.", "Marketing", "idea", "go-to-market"),
            ("paul@uni.ro", "Paul N.", "Finance", "growth", "fundraising"),
            ("nina@uni.ro", "Nina V.", "Business", "prototype", "pricing"),
            ("luca@uni.ro", "Luca B.", "Engineering", "idea", "co-founder search"),
        ]
        students = []
        for email, name, field, stage, help_needed in students_data:
            s = _user(db, email, name, models.ROLE_STUDENT)
            db.add(models.StudentProfile(
                user_id=s.id, field=field, idea_stage=stage, help_needed=help_needed,
            ))
            students.append(s)

        db.flush()

        # --- Requests: a mix of accepted, pending, and declined ---
        # (student_index, mentor_index, status, response_delay_hours or None)
        plan = [
            (0, 0, models.STATUS_ACCEPTED, 6),    # Dan -> Ana
            (2, 0, models.STATUS_ACCEPTED, 30),   # George -> Ana
            (1, 1, models.STATUS_ACCEPTED, 12),   # Elena -> Radu
            (3, 4, models.STATUS_ACCEPTED, 3),    # Sara -> Ioana
            (4, 2, models.STATUS_PENDING, None),  # Paul -> Maria (waiting)
            (5, 1, models.STATUS_PENDING, None),  # Nina -> Radu (waiting)
            (6, 3, models.STATUS_DECLINED, 48),   # Luca -> Vlad (declined)
        ]
        now = utcnow()
        for s_idx, m_idx, status_value, delay in plan:
            created = now - timedelta(days=3)
            req = models.MatchRequest(
                student_id=students[s_idx].id,
                mentor_id=mentors[m_idx].id,
                status=status_value,
                created_at=created,
                responded_at=(created + timedelta(hours=delay))
                if delay is not None else None,
            )
            db.add(req)

        db.commit()
        print(
            f"Seeded {len(students)} students, {len(mentors)} mentors, "
            f"{len(plan)} requests."
        )
        print(f"All accounts use password '{PASSWORD}'. Try logging in as dan@uni.ro.")
    finally:
        db.close()


if __name__ == "__main__":
    seed(reset="--reset" in sys.argv)
