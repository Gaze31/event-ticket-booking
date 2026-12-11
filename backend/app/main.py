import bcrypt
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import User

app = FastAPI()

#Create the tables if they dont exist yet 
Base.metadata.create_all(bind=engine)

class RegisterRequest(BaseModel):
    email:EmailStr
    password:str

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