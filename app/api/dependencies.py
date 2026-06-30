from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.infrastructure.auth import decodificar_token
from app.domain.exceptions import AcessoNaoAutorizado, PermissaoNegada
from app.domain.enums import PerfilUsuario

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


def get_current_token(token: str = Depends(oauth2_scheme)) -> dict:
    if not token:
        raise AcessoNaoAutorizado("Token de acesso não informado.")
    try:
        return decodificar_token(token)
    except JWTError:
        raise AcessoNaoAutorizado("Token inválido ou expirado.")


def require_roles(*perfis_permitidos: PerfilUsuario):
    valores_permitidos = {p.value for p in perfis_permitidos}

    def _checker(token: dict = Depends(get_current_token)) -> dict:
        perfil = token.get("perfil")
        if perfil not in valores_permitidos:
            raise PermissaoNegada(
                f"Perfil '{perfil}' não tem permissão para este recurso. "
                f"Perfis aceitos: {sorted(valores_permitidos)}."
            )
        return token

    return _checker


def get_db_session() -> Session:
    yield from get_db()
