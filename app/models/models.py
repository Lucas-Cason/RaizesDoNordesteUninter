from sqlalchemy import (
    Column, String, Boolean, DateTime, Numeric,
    Integer, Enum, ForeignKey, Text, Date, JSON
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime
import uuid


class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nome = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    senha_hash = Column(String(255), nullable=False)
    telefone = Column(String(20))
    data_nascimento = Column(Date)
    consentimento_lgpd = Column(Boolean, default=False)
    data_consentimento = Column(DateTime)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, default=datetime.utcnow)

    pedidos = relationship("Pedido", back_populates="cliente")
    fidelidade = relationship("Fidelidade", back_populates="cliente", uselist=False)


class Unidade(Base):
    __tablename__ = "unidades"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nome = Column(String(100), nullable=False)
    cidade = Column(String(100), nullable=False)
    estado = Column(String(2), nullable=False)
    endereco = Column(Text)
    tipo = Column(Enum("completa", "reduzida", name="tipo_unidade"), nullable=False)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, default=datetime.utcnow)

    pedidos = relationship("Pedido", back_populates="unidade")
    produtos_unidade = relationship("ProdutoUnidade", back_populates="unidade")


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    unidade_id = Column(UUID(as_uuid=True), ForeignKey("unidades.id"))
    nome = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    senha_hash = Column(String(255), nullable=False)
    perfil = Column(Enum("atendente", "gerente", "matriz", name="perfil_usuario"), nullable=False)
    ativo = Column(Boolean, default=True)
    criado_em = Column(DateTime, default=datetime.utcnow)


class Produto(Base):
    __tablename__ = "produtos"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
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

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    produto_id = Column(UUID(as_uuid=True), ForeignKey("produtos.id"), nullable=False)
    unidade_id = Column(UUID(as_uuid=True), ForeignKey("unidades.id"), nullable=False)
    preco_local = Column(Numeric(10, 2))
    disponivel = Column(Boolean, default=True)
    estoque = Column(Integer, default=0)

    produto = relationship("Produto", back_populates="produtos_unidade")
    unidade = relationship("Unidade", back_populates="produtos_unidade")


class Pedido(Base):
    __tablename__ = "pedidos"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cliente_id = Column(UUID(as_uuid=True), ForeignKey("clientes.id"), nullable=False)
    unidade_id = Column(UUID(as_uuid=True), ForeignKey("unidades.id"), nullable=False)
    canal = Column(Enum("app", "totem", "balcao", "pickup", name="canal_pedido"), nullable=False)
    status = Column(
        Enum("pendente", "pago", "em_preparo", "pronto", "entregue", "cancelado",
             name="status_pedido"),
        default="pendente"
    )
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

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pedido_id = Column(UUID(as_uuid=True), ForeignKey("pedidos.id"), nullable=False)
    produto_id = Column(UUID(as_uuid=True), ForeignKey("produtos.id"), nullable=False)
    quantidade = Column(Integer, nullable=False)
    preco_unitario = Column(Numeric(10, 2), nullable=False)
    subtotal = Column(Numeric(10, 2), nullable=False)

    pedido = relationship("Pedido", back_populates="itens")


class Pagamento(Base):
    __tablename__ = "pagamentos"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pedido_id = Column(UUID(as_uuid=True), ForeignKey("pedidos.id"), nullable=False)
    metodo = Column(Enum("pix", "cartao_credito", "cartao_debito", "dinheiro",
                         name="metodo_pagamento"))
    status = Column(
        Enum("pendente", "aprovado", "recusado", "estornado", name="status_pagamento"),
        default="pendente"
    )
    valor = Column(Numeric(10, 2), nullable=False)
    referencia_externa = Column(String(255))
    criado_em = Column(DateTime, default=datetime.utcnow)
    confirmado_em = Column(DateTime)

    pedido = relationship("Pedido", back_populates="pagamento")


class Fidelidade(Base):
    __tablename__ = "fidelidade"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cliente_id = Column(UUID(as_uuid=True), ForeignKey("clientes.id"), nullable=False)
    pontos_acumulados = Column(Integer, default=0)
    pontos_resgatados = Column(Integer, default=0)
    atualizado_em = Column(DateTime, default=datetime.utcnow)

    cliente = relationship("Cliente", back_populates="fidelidade")


class Auditoria(Base):
    __tablename__ = "auditoria"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    usuario_id = Column(UUID(as_uuid=True))
    entidade = Column(String(50), nullable=False)
    entidade_id = Column(UUID(as_uuid=True))
    acao = Column(Enum("criacao", "edicao", "cancelamento", "desconto", name="tipo_acao"))
    detalhe = Column(JSON)
    criado_em = Column(DateTime, default=datetime.utcnow)
