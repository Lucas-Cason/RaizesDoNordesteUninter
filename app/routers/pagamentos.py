from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Pagamento, Pedido
from app.auth import verificar_token
from pydantic import BaseModel
from datetime import datetime
from typing import Optional
import uuid

router = APIRouter(prefix="/pagamentos", tags=["Pagamentos"])


class PagamentoInput(BaseModel):
    pedido_id: uuid.UUID
    metodo: str


class ConfirmacaoInput(BaseModel):
    status: str
    referencia_externa: Optional[str] = None


@router.post("/solicitar", status_code=201)
def solicitar_pagamento(
    dados: PagamentoInput,
    token: dict = Depends(verificar_token),
    db: Session = Depends(get_db)
):
    pedido = db.query(Pedido).filter(
        Pedido.id == dados.pedido_id,
        Pedido.cliente_id == token["sub"]
    ).first()

    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")

    if pedido.status != "pendente":
        raise HTTPException(status_code=400, detail="Pedido não está pendente de pagamento")

    if db.query(Pagamento).filter(Pagamento.pedido_id == dados.pedido_id).first():
        raise HTTPException(status_code=400, detail="Pagamento já solicitado para esse pedido")

    pagamento = Pagamento(
        pedido_id=dados.pedido_id,
        metodo=dados.metodo,
        valor=pedido.total,
        status="pendente"
    )
    db.add(pagamento)
    db.commit()
    db.refresh(pagamento)

    return {
        "pagamento_id": pagamento.id,
        "status": pagamento.status,
        "valor": float(pagamento.valor),
        "mensagem": "Aguardando confirmação do serviço de pagamento"
    }


@router.patch("/{pagamento_id}/confirmar")
def confirmar_pagamento(
    pagamento_id: uuid.UUID,
    dados: ConfirmacaoInput,
    db: Session = Depends(get_db)
):
    pagamento = db.query(Pagamento).filter(Pagamento.id == pagamento_id).first()

    if not pagamento:
        raise HTTPException(status_code=404, detail="Pagamento não encontrado")

    if pagamento.status != "pendente":
        raise HTTPException(status_code=400, detail="Pagamento já processado")

    pagamento.status = dados.status
    pagamento.referencia_externa = dados.referencia_externa
    pagamento.confirmado_em = datetime.utcnow()

    pedido = db.query(Pedido).filter(Pedido.id == pagamento.pedido_id).first()
    pedido.status = "pago" if dados.status == "aprovado" else "cancelado"

    db.commit()
    return {"mensagem": f"Pagamento {dados.status} com sucesso"}
