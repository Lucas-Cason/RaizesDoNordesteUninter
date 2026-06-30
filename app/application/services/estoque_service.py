from sqlalchemy.orm import Session
from app.infrastructure.models.orm_models import ProdutoUnidade, MovimentoEstoque
from app.domain.enums import TipoMovimentoEstoque
from app.domain.exceptions import RecursoNaoEncontrado, EstoqueInsuficiente


class EstoqueService:
    def __init__(self, db: Session):
        self.db = db

    def registrar_entrada(self, produto_id: str, unidade_id: str,
                          quantidade: int, usuario_id: str, motivo: str = "Reposição") -> ProdutoUnidade:
        pu = self._buscar_produto_unidade(produto_id, unidade_id)
        pu.estoque += quantidade
        self.db.add(MovimentoEstoque(
            produto_unidade_id=pu.id, tipo=TipoMovimentoEstoque.ENTRADA,
            quantidade=quantidade, motivo=motivo, usuario_id=usuario_id
        ))
        self.db.commit()
        self.db.refresh(pu)
        return pu

    def registrar_saida(self, produto_id: str, unidade_id: str,
                        quantidade: int, usuario_id: str, motivo: str = "Ajuste manual") -> ProdutoUnidade:
        pu = self._buscar_produto_unidade(produto_id, unidade_id)
        if pu.estoque < quantidade:
            raise EstoqueInsuficiente(
                f"Estoque insuficiente. Disponível: {pu.estoque}, solicitado: {quantidade}."
            )
        pu.estoque -= quantidade
        self.db.add(MovimentoEstoque(
            produto_unidade_id=pu.id, tipo=TipoMovimentoEstoque.SAIDA,
            quantidade=quantidade, motivo=motivo, usuario_id=usuario_id
        ))
        self.db.commit()
        self.db.refresh(pu)
        return pu

    def consultar_saldo(self, unidade_id: str):
        registros = self.db.query(ProdutoUnidade).filter(
            ProdutoUnidade.unidade_id == unidade_id
        ).all()
        return [{
            "produtoId": r.produto_id,
            "nome": r.produto.nome,
            "estoque": r.estoque,
            "disponivel": r.disponivel
        } for r in registros]

    def _buscar_produto_unidade(self, produto_id: str, unidade_id: str) -> ProdutoUnidade:
        pu = self.db.query(ProdutoUnidade).filter(
            ProdutoUnidade.produto_id == produto_id,
            ProdutoUnidade.unidade_id == unidade_id
        ).first()
        if not pu:
            raise RecursoNaoEncontrado("Produto não encontrado nesta unidade.")
        return pu
