from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Cliente, Fidelidade
from app.auth import hash_senha, verificar_senha, criar_token, verificar_token
from pydantic import BaseModel, EmailStr
from datetime import datetime, date
from typing import Optional
import uuid

router = APIRouter(prefix="/clientes", tags=["Clientes"])


class ClienteCadastro(BaseModel):
    nome: str
    email: EmailStr
    senha: str
    telefone: Optional[str] = None
    data_nascimento: Optional[date] = None
    consentimento_lgpd: bool


class ClienteLogin(BaseModel):
    email: EmailStr
    senha: str


@router.post("/cadastro", status_code=201)
def cadastrar_cliente(dados: ClienteCadastro, db: Session = Depends(get_db)):
    if not dados.consentimento_lgpd:
        raise HTTPException(status_code=400, detail="Consentimento LGPD é obrigatório para cadastro")

    if db.query(Cliente).filter(Cliente.email == dados.email).first():
        raise HTTPException(status_code=400, detail="Email já cadastrado")

    cliente = Cliente(
        nome=dados.nome,
        email=dados.email,
        senha_hash=hash_senha(dados.senha),
        telefone=dados.telefone,
        data_nascimento=dados.data_nascimento,
        consentimento_lgpd=True,
        data_consentimento=datetime.utcnow()
    )
    db.add(cliente)
    db.flush()

    db.add(Fidelidade(cliente_id=cliente.id))
    db.commit()
    db.refresh(cliente)

    return {
        "id": cliente.id,
        "nome": cliente.nome,
        "email": cliente.email,
        "consentimento_lgpd": cliente.consentimento_lgpd,
        "criado_em": cliente.criado_em
    }


@router.post("/login")
def login(dados: ClienteLogin, db: Session = Depends(get_db)):
    cliente = db.query(Cliente).filter(Cliente.email == dados.email).first()

    if not cliente or not verificar_senha(dados.senha, cliente.senha_hash):
        raise HTTPException(status_code=401, detail="Email ou senha inválidos")

    if not cliente.ativo:
        raise HTTPException(status_code=403, detail="Conta desativada")

    token = criar_token({"sub": str(cliente.id), "perfil": "cliente"})
    return {"access_token": token, "token_type": "bearer"}


@router.get("/perfil")
def ver_perfil(token: dict = Depends(verificar_token), db: Session = Depends(get_db)):
    cliente = db.query(Cliente).filter(Cliente.id == token["sub"]).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    return {
        "id": cliente.id,
        "nome": cliente.nome,
        "email": cliente.email,
        "telefone": cliente.telefone
    }


@router.delete("/minha-conta", status_code=204)
def excluir_conta(token: dict = Depends(verificar_token), db: Session = Depends(get_db)):
    cliente = db.query(Cliente).filter(Cliente.id == token["sub"]).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")

    cliente.ativo = False
    cliente.email = f"anonimizado_{cliente.id}@excluido.com"
    cliente.nome = "Usuário Removido"
    cliente.telefone = None
    cliente.data_nascimento = None
    db.commit()
