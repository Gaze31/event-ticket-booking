import bcrypt
import jwt
import os
from datetime import datetime, timedelta, timezone
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import User

app = FastAPI()

#Create the tables if they dont exist yet 
Base.metadata.create_all(bind=engine)

SECRET_KEY = os.environ.get(
    "SECRET_KEY", "dev-only-secret-change-me-before-deploying-1234567890"
)
ALGORITHM = "HS256"
TOKEN_MINUTES = 60

class RegisterRequest(BaseModel):
    email:EmailStr
    password:str

class LoginRequest(BaseModel):
    email: EmailStr
    password:str

def create_access_token(user:User) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes = TOKEN_MINUTES)
    claims = {"sub": str(user.id), "role":user.role,"exp": expires}
    return jwt.encode(claims, SECRET_KEY, algorithm=ALGORITHM)

bearer_scheme = HTTPBearer(auto_error=False)

def get_current_user(
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
        db:Session = Depends(get_db),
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

@app.post("/api/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email))
    password_ok = user is not None and bcrypt.checkpw(
        payload.password.encode(), user.password_hash.encode()
    )
    if not password_ok:
        raise HTTPException(status_code = 401, detail="Invalid email or password")
    return {"access_token": create_access_token(user), "token_type":"bearer"}

@app.post("/api/auth/register", status_code = 201)
def register(payload: RegisterRequest, db:Session = Depends(get_db)):
    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing:
        raise HTTPException(status_code = 409, detail="Email already registered")
    
    password_hash = bcrypt.hashpw(
        payload.password.encode(), bcrypt.gensalt()
    ).decode()
    user = User(email=payload.email, password_hash=password_hash)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id":user.id, "email":user.email}

@app.get("/api/users/me")
def read_me(current_user: User = Depends(get_current_user)):
    return{
        "id": current_user.id,
        "email": current_user.email,
        "role": current_user.role,
    }