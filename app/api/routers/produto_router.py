from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.application.services.produto_service import ProdutoService

router = APIRouter(prefix="/produtos", tags=["Produtos"])


@router.get("/unidade/{unidade_id}")
def listar_cardapio(
    unidade_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    service = ProdutoService(db)
    return service.listar_cardapio_unidade(unidade_id, page=page, limit=limit)
