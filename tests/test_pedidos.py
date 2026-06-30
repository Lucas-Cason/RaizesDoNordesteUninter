"""
T06-T10 — Fluxo crítico de pedidos (canalPedido, estoque, status).
"""
import pytest


@pytest.fixture
def token_cliente(client):
    client.post("/auth/cadastro", json={
        "nome": "Cliente Pedido", "email": "clipedido@teste.com",
        "senha": "senha123", "consentimentoLgpd": True
    })
    r = client.post("/auth/login", json={"email": "clipedido@teste.com", "senha": "senha123"})
    return r.json()["accessToken"]


def test_T06_criar_pedido_com_itens_validos_retorna_201(client, seed_basico, token_cliente):
    r = client.post("/pedidos", json={
        "unidadeId": seed_basico["unidade_id"],
        "canalPedido": "TOTEM",
        "itens": [{"produtoId": seed_basico["produto_id"], "quantidade": 2}]
    }, headers={"Authorization": f"Bearer {token_cliente}"})
    assert r.status_code == 201
    body = r.json()
    assert body["status"] == "AGUARDANDO_PAGAMENTO"
    assert body["canalPedido"] == "TOTEM"
    assert body["total"] == 40.0


def test_T07_criar_pedido_sem_canalPedido_retorna_422(client, seed_basico, token_cliente):
    r = client.post("/pedidos", json={
        "unidadeId": seed_basico["unidade_id"],
        "itens": [{"produtoId": seed_basico["produto_id"], "quantidade": 1}]
    }, headers={"Authorization": f"Bearer {token_cliente}"})
    assert r.status_code == 422
    assert r.json()["details"][0]["field"] == "canalPedido"


def test_T08_pedido_com_produto_inexistente_retorna_404(client, seed_basico, token_cliente):
    r = client.post("/pedidos", json={
        "unidadeId": seed_basico["unidade_id"],
        "canalPedido": "APP",
        "itens": [{"produtoId": "00000000-0000-0000-0000-000000000000", "quantidade": 1}]
    }, headers={"Authorization": f"Bearer {token_cliente}"})
    assert r.status_code == 404
    assert r.json()["error"] == "RECURSO_NAO_ENCONTRADO"


def test_T09_pedido_com_estoque_insuficiente_retorna_409(client, seed_basico, token_cliente):
    r = client.post("/pedidos", json={
        "unidadeId": seed_basico["unidade_id"],
        "canalPedido": "BALCAO",
        "itens": [{"produtoId": seed_basico["produto_id"], "quantidade": 9999}]
    }, headers={"Authorization": f"Bearer {token_cliente}"})
    assert r.status_code == 409
    assert r.json()["error"] == "ESTOQUE_INSUFICIENTE"


def test_T10_cancelar_pedido_pendente_retorna_200(client, seed_basico, token_cliente):
    pedido = client.post("/pedidos", json={
        "unidadeId": seed_basico["unidade_id"],
        "canalPedido": "PICKUP",
        "itens": [{"produtoId": seed_basico["produto_id"], "quantidade": 1}]
    }, headers={"Authorization": f"Bearer {token_cliente}"})
    pedido_id = pedido.json()["pedidoId"]

    r = client.patch(f"/pedidos/{pedido_id}/cancelar",
                     headers={"Authorization": f"Bearer {token_cliente}"})
    assert r.status_code == 200
    assert r.json()["status"] == "CANCELADO"


def test_filtrar_pedidos_por_canal(client, seed_basico, token_cliente):
    client.post("/pedidos", json={
        "unidadeId": seed_basico["unidade_id"], "canalPedido": "WEB",
        "itens": [{"produtoId": seed_basico["produto_id"], "quantidade": 1}]
    }, headers={"Authorization": f"Bearer {token_cliente}"})

    login_admin = client.post("/usuarios/login", json={"email": "admin@teste.com", "senha": "Admin@123"})
    admin_token = login_admin.json()["accessToken"]

    r = client.get("/pedidos?canalPedido=WEB", headers={"Authorization": f"Bearer {admin_token}"})
    assert r.status_code == 200
    assert all(p["canalPedido"] == "WEB" for p in r.json()["data"])
