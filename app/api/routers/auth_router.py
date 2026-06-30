from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.application.services.auth_service import AuthService
from app.api.schemas.auth_schemas import (
    ClienteCadastroRequest, ClienteCadastroResponse, LoginRequest, TokenResponse
)
from app.api.dependencies import get_current_token

router = APIRouter(prefix="/auth", tags=["Auth — Clientes"])


@router.post("/cadastro", response_model=ClienteCadastroResponse, status_code=status.HTTP_201_CREATED)
def cadastrar(payload: ClienteCadastroRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    cliente = service.cadastrar_cliente(
        nome=payload.nome, email=payload.email, senha=payload.senha,
        consentimento_lgpd=payload.consentimentoLgpd,
        telefone=payload.telefone, data_nascimento=payload.dataNascimento
    )
    return ClienteCadastroResponse(
        id=cliente.id, nome=cliente.nome, email=cliente.email,
        consentimentoLgpd=cliente.consentimento_lgpd, criadoEm=cliente.criado_em
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    token, cliente = service.autenticar_cliente(payload.email, payload.senha)
    return TokenResponse(
        accessToken=token,
        user={"id": cliente.id, "nome": cliente.nome, "perfil": "CLIENTE"}
    )


@router.delete("/minha-conta", status_code=status.HTTP_204_NO_CONTENT)
def excluir_conta(token: dict = Depends(get_current_token), db: Session = Depends(get_db)):
    service = AuthService(db)
    service.anonimizar_cliente(token["sub"])
