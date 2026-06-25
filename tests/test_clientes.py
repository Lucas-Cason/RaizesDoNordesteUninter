from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


# CT01 — Cadastro com consentimento LGPD
def test_cadastro_com_lgpd():
    response = client.post("/clientes/cadastro", json={
        "nome": "Maria Silva",
        "email": "maria@test.com",
        "senha": "senha123",
        "consentimento_lgpd": True
    })
    assert response.status_code == 201
    assert response.json()["consentimento_lgpd"] == True


# CT02 — Cadastro sem consentimento LGPD
def test_cadastro_sem_lgpd():
    response = client.post("/clientes/cadastro", json={
        "nome": "João Souza",
        "email": "joao@test.com",
        "senha": "senha123",
        "consentimento_lgpd": False
    })
    assert response.status_code == 400
    assert "LGPD" in response.json()["detail"]


# CT03 — Email duplicado
def test_cadastro_email_duplicado():
    client.post("/clientes/cadastro", json={
        "nome": "Ana Lima",
        "email": "ana@test.com",
        "senha": "senha123",
        "consentimento_lgpd": True
    })
    response = client.post("/clientes/cadastro", json={
        "nome": "Ana Lima 2",
        "email": "ana@test.com",
        "senha": "outrasenha",
        "consentimento_lgpd": True
    })
    assert response.status_code == 400


# CT04 — Login com credenciais corretas
def test_login_sucesso():
    client.post("/clientes/cadastro", json={
        "nome": "Pedro Alves",
        "email": "pedro@test.com",
        "senha": "senha123",
        "consentimento_lgpd": True
    })
    response = client.post("/clientes/login", json={
        "email": "pedro@test.com",
        "senha": "senha123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()


# CT05 — Login com senha incorreta
def test_login_senha_errada():
    response = client.post("/clientes/login", json={
        "email": "pedro@test.com",
        "senha": "senhaerrada"
    })
    assert response.status_code == 401
    assert "inválidos" in response.json()["detail"]
