from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.infrastructure.database import get_db
from app.application.services.relatorio_service import UnidadeService

router = APIRouter(prefix="/unidades", tags=["Unidades"])


@router.get("")
def listar_unidades(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    service = UnidadeService(db)
    resultado = service.listar_unidades(page=page, limit=limit)
    resultado["data"] = [{
        "id": u.id, "nome": u.nome, "cidade": u.cidade,
        "estado": u.estado, "tipo": u.tipo
    } for u in resultado["data"]]
    return resultado
