from pydantic import BaseModel, EmailStr
from typing import Optional, Literal


class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str
    confirm_password: str


class VerifyEmailRequest(BaseModel):
    token: str


class CreateConversationRequest(BaseModel):
    user_id: int
    title: Optional[str] = None


class AddMessageRequest(BaseModel):
    role: Literal["user", "assistant"]
    content: str