from pydantic import BaseModel, EmailStr, Field
from datetime import date, datetime
from typing import Optional


class ClienteCadastroRequest(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    senha: str = Field(..., min_length=6)
    telefone: Optional[str] = None
    dataNascimento: Optional[date] = None
    consentimentoLgpd: bool


class ClienteCadastroResponse(BaseModel):
    id: str
    nome: str
    email: str
    consentimentoLgpd: bool
    criadoEm: datetime

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    email: EmailStr
    senha: str


class TokenResponse(BaseModel):
    accessToken: str
    tokenType: str = "Bearer"
    expiresIn: int = 3600
    user: dict
