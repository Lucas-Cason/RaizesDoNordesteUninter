from sqlalchemy.orm import Session
from app.infrastructure.models.orm_models import Usuario
from app.infrastructure.auth import verificar_senha, criar_token
from app.domain.exceptions import CredenciaisInvalidas


class UsuarioService:
    def __init__(self, db: Session):
        self.db = db

    def autenticar(self, email: str, senha: str) -> tuple[str, Usuario]:
        usuario = self.db.query(Usuario).filter(Usuario.email == email).first()
        if not usuario or not verificar_senha(senha, usuario.senha_hash):
            raise CredenciaisInvalidas("Email ou senha inválidos.")
        if not usuario.ativo:
            raise CredenciaisInvalidas("Usuário desativado.")

        token = criar_token({
            "sub": usuario.id,
            "perfil": usuario.perfil.value,
            "unidade_id": usuario.unidade_id
        })
        return token, usuario
