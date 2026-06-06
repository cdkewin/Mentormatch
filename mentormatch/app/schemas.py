"""Pydantic schemas for requests and responses."""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr


# ---- Auth ----
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: Literal["student", "mentor"]
    # Optional profile fields supplied at registration.
    field: str = ""
    idea_stage: str = ""
    help_needed: str = ""
    expertise: str = ""
    industry: str = ""
    availability_hours: int = 0
    capacity: int = 3


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---- Profiles ----
class StudentProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    field: str
    idea_stage: str
    help_needed: str


class MentorProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    expertise: str
    industry: str
    availability_hours: int
    capacity: int


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    name: str
    role: str


class MeOut(BaseModel):
    user: UserOut
    student_profile: Optional[StudentProfileOut] = None
    mentor_profile: Optional[MentorProfileOut] = None


class ProfileUpdate(BaseModel):
    """Any subset of profile fields; only those provided are updated."""
    name: Optional[str] = None
    field: Optional[str] = None
    idea_stage: Optional[str] = None
    help_needed: Optional[str] = None
    expertise: Optional[str] = None
    industry: Optional[str] = None
    availability_hours: Optional[int] = None
    capacity: Optional[int] = None


class MentorPublicOut(BaseModel):
    id: int
    name: str
    expertise: str
    industry: str
    availability_hours: int
    capacity: int


# ---- Matching / requests ----
class MentorSuggestion(BaseModel):
    mentor_id: int
    name: str
    expertise: str
    industry: str
    availability_hours: int
    score: float


class CreateRequest(BaseModel):
    mentor_id: int


class MatchRequestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    student_id: int
    mentor_id: int
    status: str
    created_at: datetime
    responded_at: Optional[datetime] = None
    # Counterpart details, populated by the router for display.
    student_name: Optional[str] = None
    student_field: Optional[str] = None
    student_help_needed: Optional[str] = None
    mentor_name: Optional[str] = None
    mentor_expertise: Optional[str] = None


# ---- Dashboard ----
class DashboardStats(BaseModel):
    total_students: int
    total_mentors: int
    students_matched: int
    match_rate: float
    unmatched_mentors: int
    mentor_utilisation: float
    avg_response_time_hours: Optional[float] = None
