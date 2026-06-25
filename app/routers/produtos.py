from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import ProdutoUnidade, Produto
from datetime import date
import uuid

router = APIRouter(prefix="/produtos", tags=["Produtos"])


@router.get("/{unidade_id}")
def listar_produtos_unidade(unidade_id: uuid.UUID, db: Session = Depends(get_db)):
    hoje = date.today()

    produtos = (
        db.query(ProdutoUnidade)
        .join(Produto)
        .filter(
            ProdutoUnidade.unidade_id == unidade_id,
            ProdutoUnidade.disponivel == True,
            ProdutoUnidade.estoque > 0
        )
        .all()
    )

    resultado = []
    for pu in produtos:
        p = pu.produto
        if p.sazonal and p.disponivel_de and p.disponivel_ate:
            if not (p.disponivel_de <= hoje <= p.disponivel_ate):
                continue
        resultado.append({
            "id": pu.produto_id,
            "nome": p.nome,
            "descricao": p.descricao,
            "categoria": p.categoria,
            "preco": float(pu.preco_local or p.preco_base),
            "estoque": pu.estoque
        })

    return resultado
