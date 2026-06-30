from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.application.services.usuario_service import UsuarioService
from app.api.schemas.auth_schemas import LoginRequest, TokenResponse

router = APIRouter(prefix="/usuarios", tags=["Usuários — Internos"])


@router.post("/login", response_model=TokenResponse)
def login_usuario(payload: LoginRequest, db: Session = Depends(get_db)):
    service = UsuarioService(db)
    token, usuario = service.autenticar(payload.email, payload.senha)
    return TokenResponse(
        accessToken=token,
        user={"id": usuario.id, "nome": usuario.nome, "perfil": usuario.perfil.value}
    )
