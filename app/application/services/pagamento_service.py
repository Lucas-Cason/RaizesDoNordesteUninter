import random
import uuid
from sqlalchemy.orm import Session
from app.infrastructure.models.orm_models import (
    Pagamento, Pedido, ItemPedido, ProdutoUnidade, Auditoria, Fidelidade, FidelidadeHistorico
)
from app.domain.enums import StatusPagamento, StatusPedido, TipoAcaoAuditoria
from app.domain.exceptions import RecursoNaoEncontrado, ConflitoDeEstado


class PagamentoServiceMock:

    def __init__(self, db: Session):
        self.db = db

    def solicitar_pagamento(self, pedido_id: str, cliente_id: str, metodo: str) -> Pagamento:
        pedido = self.db.query(Pedido).filter(
            Pedido.id == pedido_id, Pedido.cliente_id == cliente_id
        ).first()
        if not pedido:
            raise RecursoNaoEncontrado(f"Pedido {pedido_id} não encontrado.")
        if pedido.status != StatusPedido.AGUARDANDO_PAGAMENTO:
            raise ConflitoDeEstado("Pedido não está aguardando pagamento.")
        if self.db.query(Pagamento).filter(Pagamento.pedido_id == pedido_id).first():
            raise ConflitoDeEstado("Pagamento já solicitado para este pedido.")

        pagamento = Pagamento(
            pedido_id=pedido_id, metodo=metodo,
            valor=pedido.total, status=StatusPagamento.PENDENTE
        )
        self.db.add(pagamento)
        self.db.commit()
        self.db.refresh(pagamento)

        return pagamento

    def simular_resposta_gateway(self, taxa_aprovacao: float = 0.85) -> dict:
        aprovado = random.random() < taxa_aprovacao
        return {
            "status": "APROVADO" if aprovado else "RECUSADO",
            "referenciaExterna": f"MOCK-{uuid.uuid4().hex[:12].upper()}"
        }

    def confirmar_pagamento(self, pagamento_id: str, status: str,
                            referencia_externa: str | None = None) -> Pagamento:
        from datetime import datetime

        pagamento = self.db.query(Pagamento).filter(Pagamento.id == pagamento_id).first()
        if not pagamento:
            raise RecursoNaoEncontrado(f"Pagamento {pagamento_id} não encontrado.")
        if pagamento.status != StatusPagamento.PENDENTE:
            raise ConflitoDeEstado("Pagamento já foi processado anteriormente.")

        pagamento.status = StatusPagamento(status)
        pagamento.referencia_externa = referencia_externa
        pagamento.confirmado_em = datetime.utcnow()

        pedido = self.db.query(Pedido).filter(Pedido.id == pagamento.pedido_id).first()

        if pagamento.status == StatusPagamento.APROVADO:
            pedido.status = StatusPedido.PAGO
            self._baixar_estoque(pedido)
            self._creditar_fidelidade(pedido)
        else:
            pass

        self.db.add(Auditoria(
            usuario_id=None, entidade="pagamentos", entidade_id=pagamento.id,
            acao=TipoAcaoAuditoria.MUDANCA_STATUS,
            detalhe={"status": pagamento.status.value, "pedidoId": pedido.id}
        ))
        self.db.commit()
        self.db.refresh(pagamento)
        return pagamento

    def _baixar_estoque(self, pedido: Pedido):
        itens = self.db.query(ItemPedido).filter(ItemPedido.pedido_id == pedido.id).all()
        for item in itens:
            pu = self.db.query(ProdutoUnidade).filter(
                ProdutoUnidade.produto_id == item.produto_id,
                ProdutoUnidade.unidade_id == pedido.unidade_id
            ).first()
            if pu:
                pu.estoque = max(0, pu.estoque - item.quantidade)

    def _creditar_fidelidade(self, pedido: Pedido):
        fidelidade = self.db.query(Fidelidade).filter(
            Fidelidade.cliente_id == pedido.cliente_id
        ).first()
        if not fidelidade:
            return
        pontos = int(float(pedido.total) // 10)
        if pontos > 0:
            fidelidade.pontos_acumulados += pontos
            self.db.add(FidelidadeHistorico(
                fidelidade_id=fidelidade.id, pedido_id=pedido.id,
                tipo="credito", pontos=pontos,
                descricao=f"Crédito por pedido {pedido.id}"
            ))
