from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.infrastructure.models.orm_models import Pedido, Unidade
from app.domain.enums import StatusPedido


class RelatorioService:
    def __init__(self, db: Session):
        self.db = db

    def relatorio_vendas_unidade(self, unidade_id: str,
                                 data_inicio: date | None = None,
                                 data_fim: date | None = None) -> dict:
        query = self.db.query(
            func.count(Pedido.id).label("total_pedidos"),
            func.sum(Pedido.total).label("faturamento"),
            func.avg(Pedido.total).label("ticket_medio")
        ).filter(
            Pedido.unidade_id == unidade_id,
            Pedido.status.in_([StatusPedido.PAGO, StatusPedido.EM_PREPARO,
                              StatusPedido.PRONTO, StatusPedido.ENTREGUE])
        )
        if data_inicio:
            query = query.filter(Pedido.criado_em >= data_inicio)
        if data_fim:
            query = query.filter(Pedido.criado_em <= data_fim)

        r = query.first()
        return {
            "unidadeId": unidade_id,
            "totalPedidos": r.total_pedidos or 0,
            "faturamentoTotal": float(r.faturamento or 0),
            "ticketMedio": float(r.ticket_medio or 0)
        }

    def vendas_por_canal(self, unidade_id: str) -> list[dict]:
        resultados = (
            self.db.query(
                Pedido.canal_pedido,
                func.count(Pedido.id).label("total"),
                func.sum(Pedido.total).label("faturamento")
            )
            .filter(Pedido.unidade_id == unidade_id)
            .group_by(Pedido.canal_pedido)
            .all()
        )
        return [{
            "canalPedido": r.canal_pedido.value,
            "totalPedidos": r.total,
            "faturamento": float(r.faturamento or 0)
        } for r in resultados]


class UnidadeService:
    def __init__(self, db: Session):
        self.db = db

    def listar_unidades(self, page: int = 1, limit: int = 10):
        query = self.db.query(Unidade).filter(Unidade.ativo == True)
        total = query.count()
        registros = query.offset((page - 1) * limit).limit(limit).all()
        return {"data": registros, "page": page, "limit": limit, "total": total}
