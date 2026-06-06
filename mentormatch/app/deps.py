"""Authentication dependencies and role guards."""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.security import decode_token

bearer_scheme = HTTPBearer(auto_error=False)

_credentials_error = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Not authenticated",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    if credentials is None:
        raise _credentials_error
    subject = decode_token(credentials.credentials)
    if subject is None:
        raise _credentials_error
    try:
        user_id = int(subject)
    except (TypeError, ValueError):
        raise _credentials_error
    user = db.get(models.User, user_id)
    if user is None:
        raise _credentials_error
    return user


def require_student(
    user: models.User = Depends(get_current_user),
) -> models.User:
    if user.role != models.ROLE_STUDENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Students only",
        )
    return user


def require_mentor(
    user: models.User = Depends(get_current_user),
) -> models.User:
    if user.role != models.ROLE_MENTOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Mentors only",
        )
    return user
