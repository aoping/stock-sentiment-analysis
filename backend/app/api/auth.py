import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from app.auth.jwt_handler import create_token

load_dotenv()
router = APIRouter()


class LoginRequest(BaseModel):
    password: str


class LoginResponse(BaseModel):
    token: str


@router.post("/login", response_model=LoginResponse)
def login(body: LoginRequest):
    expected = os.getenv("DASHBOARD_PASSWORD", "")
    if not expected or body.password != expected:
        raise HTTPException(status_code=401, detail="密码错误")
    token = create_token(subject="dashboard_user")
    return LoginResponse(token=token)
