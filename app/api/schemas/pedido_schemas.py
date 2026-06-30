from pydantic import BaseModel, Field
from datetime import datetime
from typing import List
from app.domain.enums import CanalPedido, StatusPedido


class ItemPedidoRequest(BaseModel):
    produtoId: str
    quantidade: int = Field(..., gt=0)


class PedidoCriarRequest(BaseModel):
    unidadeId: str
    canalPedido: CanalPedido
    itens: List[ItemPedidoRequest] = Field(..., min_length=1)


class ItemPedidoResponse(BaseModel):
    produtoId: str
    quantidade: int
    precoUnitario: float
    subtotal: float


class PedidoResponse(BaseModel):
    pedidoId: str
    status: StatusPedido
    canalPedido: CanalPedido
    total: float
    createdAt: datetime

    class Config:
        from_attributes = True


class AtualizarStatusRequest(BaseModel):
    novoStatus: StatusPedido
