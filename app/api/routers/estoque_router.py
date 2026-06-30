from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.application.services.estoque_service import EstoqueService
from app.api.schemas.operacoes_schemas import MovimentoEstoqueRequest
from app.api.dependencies import require_roles
from app.domain.enums import PerfilUsuario

router = APIRouter(prefix="/estoque", tags=["Estoque"])

_PERFIS_GESTAO = require_roles(PerfilUsuario.GERENTE, PerfilUsuario.ADMIN)


@router.post("/entrada", status_code=201)
def registrar_entrada(
    payload: MovimentoEstoqueRequest,
    token: dict = Depends(_PERFIS_GESTAO),
    db: Session = Depends(get_db)
):
    service = EstoqueService(db)
    pu = service.registrar_entrada(
        payload.produtoId, payload.unidadeId, payload.quantidade,
        token["sub"], payload.motivo or "Reposição"
    )
    return {"produtoId": pu.produto_id, "estoqueAtual": pu.estoque}


@router.post("/saida", status_code=201)
def registrar_saida(
    payload: MovimentoEstoqueRequest,
    token: dict = Depends(_PERFIS_GESTAO),
    db: Session = Depends(get_db)
):
    service = EstoqueService(db)
    pu = service.registrar_saida(
        payload.produtoId, payload.unidadeId, payload.quantidade,
        token["sub"], payload.motivo or "Ajuste manual"
    )
    return {"produtoId": pu.produto_id, "estoqueAtual": pu.estoque}


@router.get("/unidade/{unidade_id}")
def consultar_saldo(
    unidade_id: str,
    token: dict = Depends(_PERFIS_GESTAO),
    db: Session = Depends(get_db)
):
    service = EstoqueService(db)
    return service.consultar_saldo(unidade_id)
