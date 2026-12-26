import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, Header,HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User

SECRET_KEY = os.environ.get(
    "SECRET_KEY", "dev-only-secret-change-me-before-deploying-1234567890"
)
if os.environ.get("APP_ENV") == "production" and SECRET_KEY.startswith("dev-only"):
    raise RuntimeError("Set SECRET_KEY before running in production")
ALGORITHM = "HS256"
TOKEN_MINUTES = 60

bearer_scheme = HTTPBearer(auto_error=False)

def create_access_token(user:User) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_MINUTES)
    claims = {"sub": str(user.id), "role":user.role, "exp":expires}
    return jwt.encode(claims, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
        db: Session = Depends(get_db),
) -> User:
    unauthorized = HTTPException(status_code=401, detail="Invalid or missing token")
    if credentials is None:
        raise unauthorized
    try:
        claims = jwt.decode(
            credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM]
        )
    except jwt.PyJWTError:
        raise unauthorized
    user = db.get(User, int(claims["sub"]))
    if user is None:
        raise unauthorized
    return user

def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user    


def require_support_key(x_support_key: str | None = Header(default=None)) -> None:
    expected = os.environ.get("SUPPORT_API_KEY")
    if not expected or not x_support_key:
        raise HTTPException(status_code=401, detail="Invalid or missing support key")
    if not secrets.compare_digest(x_support_key.encode(), expected.encode()):
        raise HTTPException(status_code=401, detail="Invalid or missing support key")