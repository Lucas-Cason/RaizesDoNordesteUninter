"""
T11-T14 — Pagamento mock e atualização de status (máquina de estados).
"""
import pytest


@pytest.fixture
def pedido_e_token(client, seed_basico):
    client.post("/auth/cadastro", json={
        "nome": "Cliente Pagto", "email": "clipagto@teste.com",
        "senha": "senha123", "consentimentoLgpd": True
    })
    login = client.post("/auth/login", json={"email": "clipagto@teste.com", "senha": "senha123"})
    token = login.json()["accessToken"]

    pedido = client.post("/pedidos", json={
        "unidadeId": seed_basico["unidade_id"], "canalPedido": "APP",
        "itens": [{"produtoId": seed_basico["produto_id"], "quantidade": 1}]
    }, headers={"Authorization": f"Bearer {token}"})
    return pedido.json()["pedidoId"], token


def test_T11_pagamento_mock_aprovado_atualiza_pedido_para_pago(client, pedido_e_token):
    pedido_id, token = pedido_e_token
    pag = client.post("/pagamentos/solicitar", json={
        "pedidoId": pedido_id, "metodo": "PIX"
    }, headers={"Authorization": f"Bearer {token}"})
    pagamento_id = pag.json()["pagamentoId"]

    r = client.patch(f"/pagamentos/{pagamento_id}/confirmar", json={"status": "APROVADO"})
    assert r.status_code == 200
    assert r.json()["status"] == "APROVADO"

    status_pedido = client.get(f"/pedidos/{pedido_id}/status",
                               headers={"Authorization": f"Bearer {token}"})
    assert status_pedido.json()["status"] == "PAGO"


def test_T12_pagamento_mock_recusado_mantem_pedido_aguardando(client, pedido_e_token):
    pedido_id, token = pedido_e_token
    pag = client.post("/pagamentos/solicitar", json={
        "pedidoId": pedido_id, "metodo": "PIX"
    }, headers={"Authorization": f"Bearer {token}"})
    pagamento_id = pag.json()["pagamentoId"]

    r = client.patch(f"/pagamentos/{pagamento_id}/confirmar", json={"status": "RECUSADO"})
    assert r.status_code == 200
    assert r.json()["status"] == "RECUSADO"

    status_pedido = client.get(f"/pedidos/{pedido_id}/status",
                               headers={"Authorization": f"Bearer {token}"})
    assert status_pedido.json()["status"] == "AGUARDANDO_PAGAMENTO"


def test_T13_atualizar_status_pago_para_em_preparo(client, pedido_e_token):
    pedido_id, token = pedido_e_token
    pag = client.post("/pagamentos/solicitar", json={
        "pedidoId": pedido_id, "metodo": "PIX"
    }, headers={"Authorization": f"Bearer {token}"})
    pagamento_id = pag.json()["pagamentoId"]
    client.patch(f"/pagamentos/{pagamento_id}/confirmar", json={"status": "APROVADO"})

    login_atend = client.post("/usuarios/login",
                              json={"email": "atendente@teste.com", "senha": "Atendente@123"})
    atend_token = login_atend.json()["accessToken"]

    r = client.patch(f"/pedidos/{pedido_id}/status", json={"novoStatus": "EM_PREPARO"},
                     headers={"Authorization": f"Bearer {atend_token}"})
    assert r.status_code == 200
    assert r.json()["status"] == "EM_PREPARO"


def test_T14_transicao_de_status_invalida_retorna_409(client, pedido_e_token):
    pedido_id, token = pedido_e_token

    login_atend = client.post("/usuarios/login",
                              json={"email": "atendente@teste.com", "senha": "Atendente@123"})
    atend_token = login_atend.json()["accessToken"]

    r = client.patch(f"/pedidos/{pedido_id}/status", json={"novoStatus": "ENTREGUE"},
                     headers={"Authorization": f"Bearer {atend_token}"})
    assert r.status_code == 409
    assert r.json()["error"] == "CONFLITO_DE_ESTADO"
