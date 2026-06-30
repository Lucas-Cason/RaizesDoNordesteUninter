from fastapi import APIRouter, Depends, Query, status
from typing import Optional
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.application.services.pedido_service import PedidoService
from app.api.schemas.pedido_schemas import (
    PedidoCriarRequest, PedidoResponse, AtualizarStatusRequest
)
from app.api.dependencies import get_current_token, require_roles
from app.domain.enums import CanalPedido, StatusPedido, PerfilUsuario

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


@router.post("", response_model=PedidoResponse, status_code=status.HTTP_201_CREATED)
def criar_pedido(
    payload: PedidoCriarRequest,
    token: dict = Depends(get_current_token),
    db: Session = Depends(get_db)
):
    service = PedidoService(db)
    pedido = service.criar_pedido(
        cliente_id=token["sub"],
        unidade_id=payload.unidadeId,
        canal_pedido=payload.canalPedido,
        itens=[{"produto_id": i.produtoId, "quantidade": i.quantidade} for i in payload.itens]
    )
    return PedidoResponse(
        pedidoId=pedido.id, status=pedido.status, canalPedido=pedido.canal_pedido,
        total=float(pedido.total), createdAt=pedido.criado_em
    )


@router.get("")
def listar_pedidos(
    canalPedido: Optional[CanalPedido] = Query(None, description="Filtra por canal de origem"),
    status_filtro: Optional[StatusPedido] = Query(None, alias="status"),
    unidadeId: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    token: dict = Depends(require_roles(PerfilUsuario.ADMIN, PerfilUsuario.GERENTE, PerfilUsuario.ATENDENTE)),
    db: Session = Depends(get_db)
):
    service = PedidoService(db)
    resultado = service.listar_pedidos(
        canal_pedido=canalPedido, status=status_filtro, unidade_id=unidadeId,
        page=page, limit=limit
    )
    resultado["data"] = [{
        "pedidoId": p.id, "status": p.status.value, "canalPedido": p.canal_pedido.value,
        "total": float(p.total), "unidadeId": p.unidade_id
    } for p in resultado["data"]]
    return resultado


@router.get("/{pedido_id}/status")
def consultar_status(
    pedido_id: str,
    token: dict = Depends(get_current_token),
    db: Session = Depends(get_db)
):
    service = PedidoService(db)
    pedido = service.consultar_status(pedido_id, token["sub"])
    return {
        "pedidoId": pedido.id,
        "status": pedido.status.value,
        "canalPedido": pedido.canal_pedido.value,
        "atualizadoEm": pedido.atualizado_em
    }


@router.patch("/{pedido_id}/status")
def atualizar_status(
    pedido_id: str,
    payload: AtualizarStatusRequest,
    token: dict = Depends(require_roles(PerfilUsuario.ATENDENTE, PerfilUsuario.GERENTE, PerfilUsuario.ADMIN)),
    db: Session = Depends(get_db)
):
    service = PedidoService(db)
    pedido = service.atualizar_status(pedido_id, payload.novoStatus, token["sub"])
    return {"pedidoId": pedido.id, "status": pedido.status.value}


@router.patch("/{pedido_id}/cancelar")
def cancelar_pedido(
    pedido_id: str,
    token: dict = Depends(get_current_token),
    db: Session = Depends(get_db)
):
    service = PedidoService(db)
    pedido = service.cancelar_pedido(pedido_id, token["sub"])
    return {"mensagem": "Pedido cancelado com sucesso.", "status": pedido.status.value}
