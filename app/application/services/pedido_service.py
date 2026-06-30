from sqlalchemy.orm import Session
from app.infrastructure.models.orm_models import (
    Pedido, ItemPedido, ProdutoUnidade, Auditoria
)
from app.domain.enums import (
    CanalPedido, StatusPedido, TRANSICOES_STATUS_PERMITIDAS, TipoAcaoAuditoria
)
from app.domain.exceptions import (
    RecursoNaoEncontrado, EstoqueInsuficiente, ConflitoDeEstado
)


class PedidoService:
    def __init__(self, db: Session):
        self.db = db

    def criar_pedido(self, cliente_id: str, unidade_id: str,
                     canal_pedido: CanalPedido, itens: list[dict]) -> Pedido:
        total = 0.0
        itens_para_salvar = []

        for item in itens:
            produto_id = item["produto_id"]
            quantidade = item["quantidade"]

            pu = (
                self.db.query(ProdutoUnidade)
                .filter(
                    ProdutoUnidade.produto_id == produto_id,
                    ProdutoUnidade.unidade_id == unidade_id,
                    ProdutoUnidade.disponivel == True,
                )
                .first()
            )
            if not pu:
                raise RecursoNaoEncontrado(
                    f"Produto {produto_id} não disponível nesta unidade.",
                    details=[{"field": "itens.produto_id", "issue": "produto/unidade não encontrado"}]
                )
            if pu.estoque < quantidade:
                raise EstoqueInsuficiente(
                    "Não há quantidade suficiente em estoque para um ou mais itens.",
                    details=[{"field": "itens.quantidade",
                             "issue": f"disponível: {pu.estoque}, solicitado: {quantidade}"}]
                )

            preco = float(pu.preco_local or pu.produto.preco_base)
            subtotal = preco * quantidade
            total += subtotal

            itens_para_salvar.append({
                "produto_unidade": pu,
                "produto_id": produto_id,
                "quantidade": quantidade,
                "preco_unitario": preco,
                "subtotal": subtotal
            })

        pedido = Pedido(
            cliente_id=cliente_id,
            unidade_id=unidade_id,
            canal_pedido=canal_pedido,
            status=StatusPedido.AGUARDANDO_PAGAMENTO,
            total=total
        )
        self.db.add(pedido)
        self.db.flush()

        for it in itens_para_salvar:
            self.db.add(ItemPedido(
                pedido_id=pedido.id,
                produto_id=it["produto_id"],
                quantidade=it["quantidade"],
                preco_unitario=it["preco_unitario"],
                subtotal=it["subtotal"]
            ))

        self._registrar_auditoria(cliente_id, "pedidos", pedido.id,
                                  TipoAcaoAuditoria.CRIACAO,
                                  {"total": total, "canalPedido": canal_pedido.value})
        self.db.commit()
        self.db.refresh(pedido)
        return pedido

    def consultar_status(self, pedido_id: str, cliente_id: str) -> Pedido:
        pedido = self._buscar_pedido_do_cliente(pedido_id, cliente_id)
        return pedido

    def listar_pedidos(self, canal_pedido: CanalPedido | None = None,
                       status: StatusPedido | None = None,
                       unidade_id: str | None = None,
                       page: int = 1, limit: int = 10):
        query = self.db.query(Pedido)
        if canal_pedido:
            query = query.filter(Pedido.canal_pedido == canal_pedido)
        if status:
            query = query.filter(Pedido.status == status)
        if unidade_id:
            query = query.filter(Pedido.unidade_id == unidade_id)

        total = query.count()
        registros = query.offset((page - 1) * limit).limit(limit).all()
        return {"data": registros, "page": page, "limit": limit, "total": total}

    def atualizar_status(self, pedido_id: str, novo_status: StatusPedido,
                         usuario_id: str) -> Pedido:
        pedido = self.db.query(Pedido).filter(Pedido.id == pedido_id).first()
        if not pedido:
            raise RecursoNaoEncontrado(f"Pedido {pedido_id} não encontrado.")

        status_atual = pedido.status
        permitidas = TRANSICOES_STATUS_PERMITIDAS.get(status_atual, [])
        if novo_status not in permitidas:
            raise ConflitoDeEstado(
                f"Transição de '{status_atual.value}' para '{novo_status.value}' não é permitida.",
                details=[{"field": "status", "issue": f"transições válidas: {[s.value for s in permitidas]}"}]
            )

        pedido.status = novo_status
        self._registrar_auditoria(usuario_id, "pedidos", pedido.id,
                                  TipoAcaoAuditoria.MUDANCA_STATUS,
                                  {"de": status_atual.value, "para": novo_status.value})
        self.db.commit()
        self.db.refresh(pedido)
        return pedido

    def cancelar_pedido(self, pedido_id: str, cliente_id: str) -> Pedido:
        pedido = self._buscar_pedido_do_cliente(pedido_id, cliente_id)

        permitidas = TRANSICOES_STATUS_PERMITIDAS.get(pedido.status, [])
        if StatusPedido.CANCELADO not in permitidas:
            raise ConflitoDeEstado(
                f"Pedido no status '{pedido.status.value}' não pode ser cancelado.",
            )

        status_anterior = pedido.status
        pedido.status = StatusPedido.CANCELADO
        self._registrar_auditoria(cliente_id, "pedidos", pedido.id,
                                  TipoAcaoAuditoria.CANCELAMENTO,
                                  {"status_anterior": status_anterior.value})
        self.db.commit()
        return pedido

    def _buscar_pedido_do_cliente(self, pedido_id: str, cliente_id: str) -> Pedido:
        pedido = self.db.query(Pedido).filter(
            Pedido.id == pedido_id, Pedido.cliente_id == cliente_id
        ).first()
        if not pedido:
            raise RecursoNaoEncontrado(f"Pedido {pedido_id} não encontrado.")
        return pedido

    def _registrar_auditoria(self, usuario_id, entidade, entidade_id, acao, detalhe):
        self.db.add(Auditoria(
            usuario_id=usuario_id, entidade=entidade, entidade_id=entidade_id,
            acao=acao, detalhe=detalhe
        ))
