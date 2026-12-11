from fastapi import FastAPI
from pydantic import BaseModel, EmailStr

app = FastAPI()

class RegisterRequest(BaseModel):
    email:EmailStr
    password:str

@app.post("/api/auth/register", status_code = 201)
def register(payload: RegisterRequest):
    return{"id":1, "email":payload.email}
