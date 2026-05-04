import uuid
from datetime import datetime
from typing import Literal

from pydantic import EmailStr, field_validator

from app.schemas.base import AppSchema


class LoginRequest(AppSchema):
    email: EmailStr
    password: str


class UserCreate(AppSchema):
    email: EmailStr
    full_name: str
    password: str

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        return v

    @field_validator("full_name")
    @classmethod
    def full_name_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("El nombre no puede estar vacío")
        return v.strip()


class UserRead(AppSchema):
    id: uuid.UUID
    email: str
    full_name: str
    is_active: bool
    role: Literal["user", "admin"]
    plan: Literal["free", "pro", "enterprise"]
    created_at: datetime


class TokenResponse(AppSchema):
    access_token: str
    token_type: str = "bearer"
    user: UserRead
