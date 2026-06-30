from pydantic import BaseModel, Field
from typing import Optional
from app.domain.enums import MetodoPagamento, StatusPagamento


class SolicitarPagamentoRequest(BaseModel):
    pedidoId: str
    metodo: MetodoPagamento


class ConfirmarPagamentoRequest(BaseModel):
    status: StatusPagamento
    referenciaExterna: Optional[str] = None


class MovimentoEstoqueRequest(BaseModel):
    produtoId: str
    unidadeId: str
    quantidade: int = Field(..., gt=0)
    motivo: Optional[str] = None


class ResgatarPontosRequest(BaseModel):
    pontos: int = Field(..., gt=0)
