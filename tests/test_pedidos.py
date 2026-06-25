from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def obter_token():
    client.post("/clientes/cadastro", json={
        "nome": "Teste Pedido",
        "email": "testepedido@test.com",
        "senha": "senha123",
        "consentimento_lgpd": True
    })
    response = client.post("/clientes/login", json={
        "email": "testepedido@test.com",
        "senha": "senha123"
    })
    return response.json()["access_token"]


# CT09 — Criar pedido sem token JWT
def test_criar_pedido_sem_autenticacao():
    response = client.post("/pedidos", json={
        "unidade_id": "00000000-0000-0000-0000-000000000001",
        "canal": "app",
        "itens": []
    })
    assert response.status_code == 401


# CT10 — Produto indisponível na unidade
def test_produto_indisponivel_na_unidade():
    token = obter_token()
    response = client.post("/pedidos", json={
        "unidade_id": "00000000-0000-0000-0000-000000000001",
        "canal": "app",
        "itens": [
            {"produto_id": "00000000-0000-0000-0000-000000000999", "quantidade": 1}
        ]
    }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404
