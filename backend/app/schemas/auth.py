from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from uuid import UUID
from datetime import datetime


class UsuarioBase(BaseModel):
    """Schema base para Usuario"""
    email: EmailStr
    nombre: str = Field(..., min_length=1, max_length=100)


class UsuarioCreate(UsuarioBase):
    """Schema para crear un usuario"""
    password: str = Field(..., min_length=8, max_length=100)


class UsuarioUpdate(BaseModel):
    """Schema para actualizar un usuario"""
    nombre: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=8, max_length=100)


class UsuarioResponse(UsuarioBase):
    """Schema para respuesta de usuario"""
    id: UUID
    twilio_phone_number: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    """Schema para token de autenticación"""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema para datos del token"""
    user_id: Optional[UUID] = None
    email: Optional[str] = None


class LoginRequest(BaseModel):
    """Schema para request de login"""
    email: EmailStr
    password: str
