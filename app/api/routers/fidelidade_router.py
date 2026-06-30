from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.application.services.fidelidade_service import FidelidadeService
from app.api.schemas.operacoes_schemas import ResgatarPontosRequest
from app.api.dependencies import get_current_token
from app.domain.exceptions import PermissaoNegada

router = APIRouter(prefix="/fidelidade", tags=["Fidelidade"])


@router.get("/{cliente_id}/saldo")
def consultar_saldo(
    cliente_id: str,
    token: dict = Depends(get_current_token),
    db: Session = Depends(get_db)
):
    if token["sub"] != cliente_id:
        raise PermissaoNegada("Você só pode consultar o seu próprio saldo de fidelidade.")
    service = FidelidadeService(db)
    return service.consultar_saldo(cliente_id)


@router.post("/{cliente_id}/resgatar")
def resgatar_pontos(
    cliente_id: str,
    payload: ResgatarPontosRequest,
    token: dict = Depends(get_current_token),
    db: Session = Depends(get_db)
):
    if token["sub"] != cliente_id:
        raise PermissaoNegada("Você só pode resgatar pontos da sua própria conta.")
    service = FidelidadeService(db)
    return service.resgatar_pontos(cliente_id, payload.pontos)


@router.get("/{cliente_id}/historico")
def historico_pontos(
    cliente_id: str,
    token: dict = Depends(get_current_token),
    db: Session = Depends(get_db)
):
    if token["sub"] != cliente_id:
        raise PermissaoNegada("Você só pode consultar o seu próprio histórico.")
    service = FidelidadeService(db)
    historico = service.historico(cliente_id)
    return [{
        "tipo": h.tipo, "pontos": h.pontos, "descricao": h.descricao,
        "criadoEm": h.criado_em
    } for h in historico]
