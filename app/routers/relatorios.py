from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.models import Pedido
from app.auth import verificar_token
from datetime import date
from typing import Optional
import uuid

router = APIRouter(prefix="/relatorios", tags=["Relatórios"])


@router.get("/vendas/{unidade_id}")
def relatorio_vendas(
    unidade_id: uuid.UUID,
    data_inicio: Optional[date] = None,
    data_fim: Optional[date] = None,
    token: dict = Depends(verificar_token),
    db: Session = Depends(get_db)
):
    if token.get("perfil") not in ["matriz", "gerente"]:
        raise HTTPException(status_code=403, detail="Acesso restrito à gestão")

    query = db.query(
        func.count(Pedido.id).label("total_pedidos"),
        func.sum(Pedido.total).label("faturamento_total"),
        func.avg(Pedido.total).label("ticket_medio")
    ).filter(
        Pedido.unidade_id == unidade_id,
        Pedido.status.in_(["pago", "entregue"])
    )

    if data_inicio:
        query = query.filter(Pedido.criado_em >= data_inicio)
    if data_fim:
        query = query.filter(Pedido.criado_em <= data_fim)

    resultado = query.first()

    return {
        "unidade_id": unidade_id,
        "periodo": {
            "inicio": str(data_inicio) if data_inicio else None,
            "fim": str(data_fim) if data_fim else None
        },
        "total_pedidos": resultado.total_pedidos or 0,
        "faturamento_total": float(resultado.faturamento_total or 0),
        "ticket_medio": float(resultado.ticket_medio or 0)
    }
