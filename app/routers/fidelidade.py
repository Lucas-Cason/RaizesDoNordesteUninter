from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Fidelidade
from app.auth import verificar_token
import uuid

router = APIRouter(prefix="/fidelidade", tags=["Fidelidade"])


@router.get("/{cliente_id}")
def consultar_pontos(
    cliente_id: uuid.UUID,
    token: dict = Depends(verificar_token),
    db: Session = Depends(get_db)
):
    if str(cliente_id) != token["sub"]:
        raise HTTPException(status_code=403, detail="Acesso negado")

    fidelidade = db.query(Fidelidade).filter(
        Fidelidade.cliente_id == cliente_id
    ).first()

    if not fidelidade:
        raise HTTPException(status_code=404, detail="Registro de fidelidade não encontrado")

    pontos_disponiveis = fidelidade.pontos_acumulados - fidelidade.pontos_resgatados

    return {
        "cliente_id": cliente_id,
        "pontos_acumulados": fidelidade.pontos_acumulados,
        "pontos_resgatados": fidelidade.pontos_resgatados,
        "pontos_disponiveis": pontos_disponiveis,
        "atualizado_em": fidelidade.atualizado_em
    }
