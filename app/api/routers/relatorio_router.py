from fastapi import APIRouter, Depends, Query
from typing import Optional
from datetime import date
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.application.services.relatorio_service import RelatorioService
from app.api.dependencies import require_roles
from app.domain.enums import PerfilUsuario

router = APIRouter(prefix="/relatorios", tags=["Relatórios"])


@router.get("/vendas/{unidade_id}")
def relatorio_vendas(
    unidade_id: str,
    dataInicio: Optional[date] = Query(None),
    dataFim: Optional[date] = Query(None),
    token: dict = Depends(require_roles(PerfilUsuario.ADMIN, PerfilUsuario.GERENTE)),
    db: Session = Depends(get_db)
):
    service = RelatorioService(db)
    return service.relatorio_vendas_unidade(unidade_id, dataInicio, dataFim)


@router.get("/vendas/{unidade_id}/por-canal")
def vendas_por_canal(
    unidade_id: str,
    token: dict = Depends(require_roles(PerfilUsuario.ADMIN, PerfilUsuario.GERENTE)),
    db: Session = Depends(get_db)
):
    service = RelatorioService(db)
    return service.vendas_por_canal(unidade_id)
