from datetime import datetime, date
from sqlalchemy.orm import Session
from app.infrastructure.models.orm_models import Cliente, Fidelidade
from app.infrastructure.auth import hash_senha, verificar_senha, criar_token
from app.domain.exceptions import (
    ConsentimentoLGPDObrigatorio, ConflitoDeEstado, CredenciaisInvalidas
)


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def cadastrar_cliente(self, nome: str, email: str, senha: str,
                          consentimento_lgpd: bool,
                          telefone: str | None = None,
                          data_nascimento: date | None = None) -> Cliente:
        if not consentimento_lgpd:
            raise ConsentimentoLGPDObrigatorio(
                "Consentimento LGPD é obrigatório para realizar o cadastro.",
                details=[{"field": "consentimento_lgpd", "issue": "deve ser true"}]
            )

        if self.db.query(Cliente).filter(Cliente.email == email).first():
            raise ConflitoDeEstado(
                "Já existe um cliente cadastrado com este email.",
                details=[{"field": "email", "issue": "email já cadastrado"}]
            )

        cliente = Cliente(
            nome=nome, email=email,
            senha_hash=hash_senha(senha),
            telefone=telefone,
            data_nascimento=data_nascimento,
            consentimento_lgpd=True,
            data_consentimento=datetime.utcnow()
        )
        self.db.add(cliente)
        self.db.flush()
        self.db.add(Fidelidade(cliente_id=cliente.id))
        self.db.commit()
        self.db.refresh(cliente)
        return cliente

    def autenticar_cliente(self, email: str, senha: str) -> tuple[str, Cliente]:
        cliente = self.db.query(Cliente).filter(Cliente.email == email).first()
        if not cliente or not verificar_senha(senha, cliente.senha_hash):
            raise CredenciaisInvalidas("Email ou senha inválidos.")
        if not cliente.ativo:
            raise CredenciaisInvalidas("Conta desativada.")

        token = criar_token({"sub": cliente.id, "perfil": "CLIENTE"})
        return token, cliente

    def anonimizar_cliente(self, cliente_id: str) -> None:
        cliente = self.db.query(Cliente).filter(Cliente.id == cliente_id).first()
        if not cliente:
            return
        cliente.ativo = False
        cliente.email = f"anonimizado_{cliente.id}@excluido.com"
        cliente.nome = "Usuário Removido"
        cliente.telefone = None
        cliente.data_nascimento = None
        self.db.commit()
