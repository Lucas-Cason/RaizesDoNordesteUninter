from sqlalchemy.orm import Session
from app.infrastructure.models.orm_models import Fidelidade, FidelidadeHistorico
from app.domain.exceptions import RecursoNaoEncontrado, RequisicaoInvalida

PONTOS_POR_REAL_DESCONTO = 10


class FidelidadeService:
    def __init__(self, db: Session):
        self.db = db

    def consultar_saldo(self, cliente_id: str) -> dict:
        f = self._buscar(cliente_id)
        disponiveis = f.pontos_acumulados - f.pontos_resgatados
        return {
            "pontosAcumulados": f.pontos_acumulados,
            "pontosResgatados": f.pontos_resgatados,
            "pontosDisponiveis": disponiveis,
            "valorDescontoDisponivel": round(disponiveis / PONTOS_POR_REAL_DESCONTO, 2)
        }

    def resgatar_pontos(self, cliente_id: str, pontos: int) -> dict:
        f = self._buscar(cliente_id)
        disponiveis = f.pontos_acumulados - f.pontos_resgatados

        if pontos <= 0:
            raise RequisicaoInvalida("Quantidade de pontos a resgatar deve ser positiva.")
        if pontos > disponiveis:
            raise RequisicaoInvalida(
                "Saldo de pontos insuficiente para o resgate.",
                details=[{"field": "pontos", "issue": f"disponível: {disponiveis}"}]
            )

        f.pontos_resgatados += pontos
        self.db.add(FidelidadeHistorico(
            fidelidade_id=f.id, tipo="debito", pontos=pontos,
            descricao="Resgate de pontos como desconto"
        ))
        self.db.commit()

        valor_desconto = round(pontos / PONTOS_POR_REAL_DESCONTO, 2)
        return {"pontosResgatados": pontos, "valorDesconto": valor_desconto}

    def historico(self, cliente_id: str):
        f = self._buscar(cliente_id)
        return self.db.query(FidelidadeHistorico).filter(
            FidelidadeHistorico.fidelidade_id == f.id
        ).order_by(FidelidadeHistorico.criado_em.desc()).all()

    def _buscar(self, cliente_id: str) -> Fidelidade:
        f = self.db.query(Fidelidade).filter(Fidelidade.cliente_id == cliente_id).first()
        if not f:
            raise RecursoNaoEncontrado("Registro de fidelidade não encontrado.")
        return f
