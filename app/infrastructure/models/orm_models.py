from sqlalchemy import (
    Column, String, Boolean, DateTime, Numeric,
    Integer, Enum, ForeignKey, Text, Date, JSON
)
from sqlalchemy.orm import relationship
from app.infrastructure.database import Base
from app.domain.enums import (
    CanalPedido, StatusPedido, StatusPagamento, MetodoPagamento,
    PerfilUsuario, TipoMovimentoEstoque, TipoAcaoAuditoria
)
from datetime import datetime
import uuid


def gerar_uuid():
    return str(uuid.uuid4())


class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(String(36), primary_key=True, default=gerar_uuid)
    nome = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    senha_hash = Column(String(255), nullable=False)
    telefone = Column(String(20))
    data_nascimento = Column(Date)
    consentimento_lgpd = Column(Boolean, default=False)
    data_consentimento = Column(DateTime)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, default=datetime.utcnow)

    pedidos = relationship("Pedido", back_populates="cliente")
    fidelidade = relationship("Fidelidade", back_populates="cliente", uselist=False)


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(String(36), primary_key=True, default=gerar_uuid)
    unidade_id = Column(String(36), ForeignKey("unidades.id"), nullable=True)
    nome = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    senha_hash = Column(String(255), nullable=False)
    perfil = Column(Enum(PerfilUsuario), nullable=False)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, default=datetime.utcnow)

    unidade = relationship("Unidade", back_populates="usuarios")


class Unidade(Base):
    __tablename__ = "unidades"

    id = Column(String(36), primary_key=True, default=gerar_uuid)
    nome = Column(String(100), nullable=False)
    cidade = Column(String(100), nullable=False)
    estado = Column(String(2), nullable=False)
    endereco = Column(Text)
    tipo = Column(Enum("completa", "reduzida", name="tipo_unidade"), nullable=False)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, default=datetime.utcnow)

    usuarios = relationship("Usuario", back_populates="unidade")
    pedidos = relationship("Pedido", back_populates="unidade")
    produtos_unidade = relationship("ProdutoUnidade", back_populates="unidade")


class Produto(Base):
    __tablename__ = "produtos"

    id = Column(String(36), primary_key=True, default=gerar_uuid)
    nome = Column(String(100), nullable=False)
    descricao = Column(Text)
    categoria = Column(String(50))
    preco_base = Column(Numeric(10, 2), nullable=False)
    sazonal = Column(Boolean, default=False)
    disponivel_de = Column(Date)
    disponivel_ate = Column(Date)
    criado_em = Column(DateTime, default=datetime.utcnow)

    produtos_unidade = relationship("ProdutoUnidade", back_populates="produto")


class ProdutoUnidade(Base):
    __tablename__ = "produtos_unidade"

    id = Column(String(36), primary_key=True, default=gerar_uuid)
    produto_id = Column(String(36), ForeignKey("produtos.id"), nullable=False)
    unidade_id = Column(String(36), ForeignKey("unidades.id"), nullable=False)
    preco_local = Column(Numeric(10, 2))
    disponivel = Column(Boolean, default=True)
    estoque = Column(Integer, default=0)

    produto = relationship("Produto", back_populates="produtos_unidade")
    unidade = relationship("Unidade", back_populates="produtos_unidade")
    movimentos = relationship("MovimentoEstoque", back_populates="produto_unidade")


class MovimentoEstoque(Base):
    __tablename__ = "movimentos_estoque"

    id = Column(String(36), primary_key=True, default=gerar_uuid)
    produto_unidade_id = Column(String(36), ForeignKey("produtos_unidade.id"), nullable=False)
    tipo = Column(Enum(TipoMovimentoEstoque), nullable=False)
    quantidade = Column(Integer, nullable=False)
    motivo = Column(String(255))
    usuario_id = Column(String(36))
    criado_em = Column(DateTime, default=datetime.utcnow)

    produto_unidade = relationship("ProdutoUnidade", back_populates="movimentos")


class Pedido(Base):
    __tablename__ = "pedidos"

    id = Column(String(36), primary_key=True, default=gerar_uuid)
    cliente_id = Column(String(36), ForeignKey("clientes.id"), nullable=False)
    unidade_id = Column(String(36), ForeignKey("unidades.id"), nullable=False)
    canal_pedido = Column(Enum(CanalPedido), nullable=False)  # multicanalidade — obrigatório
    status = Column(Enum(StatusPedido), default=StatusPedido.AGUARDANDO_PAGAMENTO, nullable=False)
    total = Column(Numeric(10, 2), nullable=False)
    desconto_aplicado = Column(Numeric(10, 2), default=0)
    criado_em = Column(DateTime, default=datetime.utcnow)
    atualizado_em = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    cliente = relationship("Cliente", back_populates="pedidos")
    unidade = relationship("Unidade", back_populates="pedidos")
    itens = relationship("ItemPedido", back_populates="pedido")
    pagamento = relationship("Pagamento", back_populates="pedido", uselist=False)


class ItemPedido(Base):
    __tablename__ = "itens_pedido"

    id = Column(String(36), primary_key=True, default=gerar_uuid)
    pedido_id = Column(String(36), ForeignKey("pedidos.id"), nullable=False)
    produto_id = Column(String(36), ForeignKey("produtos.id"), nullable=False)
    quantidade = Column(Integer, nullable=False)
    preco_unitario = Column(Numeric(10, 2), nullable=False)
    subtotal = Column(Numeric(10, 2), nullable=False)

    pedido = relationship("Pedido", back_populates="itens")


class Pagamento(Base):
    __tablename__ = "pagamentos"

    id = Column(String(36), primary_key=True, default=gerar_uuid)
    pedido_id = Column(String(36), ForeignKey("pedidos.id"), nullable=False)
    metodo = Column(Enum(MetodoPagamento), nullable=False)
    status = Column(Enum(StatusPagamento), default=StatusPagamento.PENDENTE)
    valor = Column(Numeric(10, 2), nullable=False)
    referencia_externa = Column(String(255))
    criado_em = Column(DateTime, default=datetime.utcnow)
    confirmado_em = Column(DateTime)

    pedido = relationship("Pedido", back_populates="pagamento")


class Fidelidade(Base):
    __tablename__ = "fidelidade"

    id = Column(String(36), primary_key=True, default=gerar_uuid)
    cliente_id = Column(String(36), ForeignKey("clientes.id"), nullable=False)
    pontos_acumulados = Column(Integer, default=0)
    pontos_resgatados = Column(Integer, default=0)
    atualizado_em = Column(DateTime, default=datetime.utcnow)

    cliente = relationship("Cliente", back_populates="fidelidade")
    historico = relationship("FidelidadeHistorico", back_populates="fidelidade")


class FidelidadeHistorico(Base):
    __tablename__ = "fidelidade_historico"

    id = Column(String(36), primary_key=True, default=gerar_uuid)
    fidelidade_id = Column(String(36), ForeignKey("fidelidade.id"), nullable=False)
    pedido_id = Column(String(36), ForeignKey("pedidos.id"), nullable=True)
    tipo = Column(Enum("credito", "debito", name="tipo_movimento_fidelidade"), nullable=False)
    pontos = Column(Integer, nullable=False)
    descricao = Column(String(255))
    criado_em = Column(DateTime, default=datetime.utcnow)

    fidelidade = relationship("Fidelidade", back_populates="historico")


class Auditoria(Base):
    __tablename__ = "auditoria"

    id = Column(String(36), primary_key=True, default=gerar_uuid)
    usuario_id = Column(String(36))
    entidade = Column(String(50), nullable=False)
    entidade_id = Column(String(36))
    acao = Column(Enum(TipoAcaoAuditoria), nullable=False)
    detalhe = Column(JSON)
    criado_em = Column(DateTime, default=datetime.utcnow)
