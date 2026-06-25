from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Pedido, ItemPedido, ProdutoUnidade, Auditoria
from app.auth import verificar_token
from pydantic import BaseModel
from typing import List
from datetime import datetime
import uuid

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


class ItemInput(BaseModel):
    produto_id: uuid.UUID
    quantidade: int


class PedidoInput(BaseModel):
    unidade_id: uuid.UUID
    canal: str
    itens: List[ItemInput]


@router.post("", status_code=201)
def criar_pedido(
    dados: PedidoInput,
    token: dict = Depends(verificar_token),
    db: Session = Depends(get_db)
):
    total = 0.0
    itens_salvar = []

    for item in dados.itens:
        pu = db.query(ProdutoUnidade).filter(
            ProdutoUnidade.produto_id == item.produto_id,
            ProdutoUnidade.unidade_id == dados.unidade_id,
            ProdutoUnidade.disponivel == True
        ).first()

        if not pu:
            raise HTTPException(
                status_code=404,
                detail=f"Produto {item.produto_id} não disponível nessa unidade"
            )

        if pu.estoque < item.quantidade:
            raise HTTPException(
                status_code=400,
                detail=f"Estoque insuficiente para o produto {item.produto_id}"
            )

        preco = float(pu.preco_local or pu.produto.preco_base)
        subtotal = preco * item.quantidade
        total += subtotal

        itens_salvar.append(ItemPedido(
            produto_id=item.produto_id,
            quantidade=item.quantidade,
            preco_unitario=preco,
            subtotal=subtotal
        ))

        pu.estoque -= item.quantidade

    pedido = Pedido(
        cliente_id=token["sub"],
        unidade_id=dados.unidade_id,
        canal=dados.canal,
        total=total
    )
    db.add(pedido)
    db.flush()

    for it in itens_salvar:
        it.pedido_id = pedido.id
        db.add(it)

    db.add(Auditoria(
        usuario_id=token["sub"],
        entidade="pedidos",
        entidade_id=pedido.id,
        acao="criacao",
        detalhe={"total": total, "canal": dados.canal}
    ))

    db.commit()
    db.refresh(pedido)

    return {
        "id": pedido.id,
        "status": pedido.status,
        "total": float(pedido.total),
        "canal": pedido.canal,
        "criado_em": pedido.criado_em
    }


@router.get("/{pedido_id}/status")
def consultar_status(
    pedido_id: uuid.UUID,
    token: dict = Depends(verificar_token),
    db: Session = Depends(get_db)
):
    pedido = db.query(Pedido).filter(
        Pedido.id == pedido_id,
        Pedido.cliente_id == token["sub"]
    ).first()

    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")

    return {
        "pedido_id": pedido.id,
        "status": pedido.status,
        "total": float(pedido.total),
        "atualizado_em": pedido.atualizado_em
    }


@router.patch("/{pedido_id}/cancelar")
def cancelar_pedido(
    pedido_id: uuid.UUID,
    token: dict = Depends(verificar_token),
    db: Session = Depends(get_db)
):
    pedido = db.query(Pedido).filter(
        Pedido.id == pedido_id,
        Pedido.cliente_id == token["sub"]
    ).first()

    if not pedido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")

    if pedido.status not in ["pendente", "pago"]:
        raise HTTPException(
            status_code=400,
            detail="Pedido não pode ser cancelado nesse status"
        )

    status_anterior = pedido.status
    pedido.status = "cancelado"

    db.add(Auditoria(
        usuario_id=token["sub"],
        entidade="pedidos",
        entidade_id=pedido.id,
        acao="cancelamento",
        detalhe={"status_anterior": status_anterior}
    ))

    db.commit()
    return {"mensagem": "Pedido cancelado com sucesso"}
