from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.application.services.pagamento_service import PagamentoServiceMock
from app.api.schemas.operacoes_schemas import SolicitarPagamentoRequest, ConfirmarPagamentoRequest
from app.api.dependencies import get_current_token

router = APIRouter(prefix="/pagamentos", tags=["Pagamentos (Mock)"])


@router.post("/solicitar", status_code=status.HTTP_201_CREATED)
def solicitar_pagamento(
    payload: SolicitarPagamentoRequest,
    token: dict = Depends(get_current_token),
    db: Session = Depends(get_db)
):
    service = PagamentoServiceMock(db)
    pagamento = service.solicitar_pagamento(payload.pedidoId, token["sub"], payload.metodo)
    return {
        "pagamentoId": pagamento.id,
        "status": pagamento.status.value,
        "valor": float(pagamento.valor),
        "mensagem": "Pagamento solicitado. Aguardando confirmação do gateway (mock)."
    }


@router.post("/{pagamento_id}/simular-gateway")
def simular_resposta_gateway(pagamento_id: str, db: Session = Depends(get_db)):
    service = PagamentoServiceMock(db)
    return service.simular_resposta_gateway()


@router.patch("/{pagamento_id}/confirmar")
def confirmar_pagamento(
    pagamento_id: str,
    payload: ConfirmarPagamentoRequest,
    db: Session = Depends(get_db)
):
    service = PagamentoServiceMock(db)
    pagamento = service.confirmar_pagamento(
        pagamento_id, payload.status.value, payload.referenciaExterna
    )
    return {
        "pagamentoId": pagamento.id,
        "status": pagamento.status.value,
        "mensagem": f"Pagamento {pagamento.status.value.lower()} processado com sucesso."
    }
