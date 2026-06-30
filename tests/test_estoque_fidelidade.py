"""
T15-T18 — Estoque por unidade e Fidelização.
"""
import pytest


@pytest.fixture
def token_gerente(client):
    r = client.post("/usuarios/login", json={"email": "gerente@teste.com", "senha": "Gerente@123"})
    return r.json()["accessToken"]


def test_T15_registrar_entrada_de_estoque(client, seed_basico, token_gerente):
    r = client.post("/estoque/entrada", json={
        "produtoId": seed_basico["produto_id"],
        "unidadeId": seed_basico["unidade_id"],
        "quantidade": 5
    }, headers={"Authorization": f"Bearer {token_gerente}"})
    assert r.status_code == 201
    assert r.json()["estoqueAtual"] >= 5


def test_T16_saida_de_estoque_maior_que_disponivel_retorna_409(client, seed_basico, token_gerente):
    r = client.post("/estoque/saida", json={
        "produtoId": seed_basico["produto_id"],
        "unidadeId": seed_basico["unidade_id"],
        "quantidade": 99999
    }, headers={"Authorization": f"Bearer {token_gerente}"})
    assert r.status_code == 409
    assert r.json()["error"] == "ESTOQUE_INSUFICIENTE"


def test_T17_cliente_sem_role_nao_acessa_estoque_403(client, seed_basico):
    client.post("/auth/cadastro", json={
        "nome": "Cliente Estoque", "email": "cliestoque@teste.com",
        "senha": "senha123", "consentimentoLgpd": True
    })
    login = client.post("/auth/login", json={"email": "cliestoque@teste.com", "senha": "senha123"})
    token = login.json()["accessToken"]

    r = client.get(f"/estoque/unidade/{seed_basico['unidade_id']}",
                   headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403


def test_T18_resgatar_mais_pontos_do_que_o_saldo_retorna_422(client, seed_basico):
    cadastro = client.post("/auth/cadastro", json={
        "nome": "Cliente Fidelidade", "email": "clifid@teste.com",
        "senha": "senha123", "consentimentoLgpd": True
    })
    cliente_id = cadastro.json()["id"]
    login = client.post("/auth/login", json={"email": "clifid@teste.com", "senha": "senha123"})
    token = login.json()["accessToken"]

    r = client.post(f"/fidelidade/{cliente_id}/resgatar", json={"pontos": 999999},
                    headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 422
    assert r.json()["error"] == "REQUISICAO_INVALIDA"
