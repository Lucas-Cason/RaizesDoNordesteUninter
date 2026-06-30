import os
os.environ["DATABASE_URL"] = "sqlite:///./test_raizes.db"

import pytest
from fastapi.testclient import TestClient
from app.infrastructure.database import Base, engine
from app.infrastructure.models.orm_models import Unidade, Produto, ProdutoUnidade, Usuario
from app.infrastructure.auth import hash_senha
from app.domain.enums import PerfilUsuario


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    if os.path.exists("./test_raizes.db"):
        os.remove("./test_raizes.db")


@pytest.fixture(scope="session")
def client():
    from app.main import app
    return TestClient(app)


@pytest.fixture(scope="session")
def seed_basico():
    from app.infrastructure.database import SessionLocal
    db = SessionLocal()

    unidade = Unidade(nome="Unidade Teste", cidade="Recife", estado="PE",
                      tipo="completa", ativo=True)
    db.add(unidade)
    db.flush()

    produto = Produto(nome="Tapioca Teste", categoria="Tapioca", preco_base=20.0, sazonal=False)
    db.add(produto)
    db.flush()

    pu = ProdutoUnidade(produto_id=produto.id, unidade_id=unidade.id,
                       preco_local=20.0, disponivel=True, estoque=10)
    db.add(pu)

    db.add(Usuario(nome="Admin", email="admin@teste.com",
                  senha_hash=hash_senha("Admin@123"), perfil=PerfilUsuario.ADMIN))
    db.add(Usuario(nome="Gerente", email="gerente@teste.com", unidade_id=unidade.id,
                  senha_hash=hash_senha("Gerente@123"), perfil=PerfilUsuario.GERENTE))
    db.add(Usuario(nome="Atendente", email="atendente@teste.com", unidade_id=unidade.id,
                  senha_hash=hash_senha("Atendente@123"), perfil=PerfilUsuario.ATENDENTE))

    db.commit()
    dados = {"unidade_id": unidade.id, "produto_id": produto.id}
    db.close()
    return dados
