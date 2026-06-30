from datetime import date
from sqlalchemy.orm import Session
from app.infrastructure.models.orm_models import ProdutoUnidade, Produto


class ProdutoService:
    def __init__(self, db: Session):
        self.db = db

    def listar_cardapio_unidade(self, unidade_id: str, page: int = 1, limit: int = 10):
        hoje = date.today()

        query = (
            self.db.query(ProdutoUnidade)
            .join(Produto)
            .filter(
                ProdutoUnidade.unidade_id == unidade_id,
                ProdutoUnidade.disponivel == True,
            )
        )
        total = query.count()
        registros = query.offset((page - 1) * limit).limit(limit).all()

        resultado = []
        for pu in registros:
            p = pu.produto
            if p.sazonal and p.disponivel_de and p.disponivel_ate:
                if not (p.disponivel_de <= hoje <= p.disponivel_ate):
                    continue
            resultado.append({
                "produtoId": pu.produto_id,
                "nome": p.nome,
                "categoria": p.categoria,
                "preco": float(pu.preco_local or p.preco_base),
                "estoque": pu.estoque,
                "sazonal": p.sazonal,
            })

        return {
            "data": resultado,
            "page": page,
            "limit": limit,
            "total": total
        }
