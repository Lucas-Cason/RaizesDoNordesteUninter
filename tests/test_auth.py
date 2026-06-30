"""
T01-T05 — Autenticação e autorização.
"""


def test_T01_login_valido_apos_cadastro(client):
    client.post("/auth/cadastro", json={
        "nome": "Carlos Lima", "email": "carlos@teste.com",
        "senha": "senha123", "consentimentoLgpd": True
    })
    r = client.post("/auth/login", json={"email": "carlos@teste.com", "senha": "senha123"})
    assert r.status_code == 200
    assert "accessToken" in r.json()


def test_T02_acesso_sem_token_retorna_401(client):
    r = client.get("/pedidos")
    assert r.status_code == 401
    body = r.json()
    assert body["error"] == "ACESSO_NAO_AUTORIZADO"


def test_T03_acesso_com_perfil_sem_permissao_retorna_403(client):
    client.post("/auth/cadastro", json={
        "nome": "Cliente Sem Perm", "email": "semperm@teste.com",
        "senha": "senha123", "consentimentoLgpd": True
    })
    login = client.post("/auth/login", json={"email": "semperm@teste.com", "senha": "senha123"})
    token = login.json()["accessToken"]

    r = client.get("/pedidos", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403
    assert r.json()["error"] == "PERMISSAO_NEGADA"


def test_T04_cadastro_sem_consentimento_lgpd_retorna_422(client):
    r = client.post("/auth/cadastro", json={
        "nome": "Sem LGPD", "email": "semlgpd@teste.com",
        "senha": "senha123", "consentimentoLgpd": False
    })
    assert r.status_code == 422
    assert r.json()["error"] == "CONSENTIMENTO_LGPD_OBRIGATORIO"


def test_T05_email_duplicado_retorna_409(client):
    client.post("/auth/cadastro", json={
        "nome": "Duplicado", "email": "dup@teste.com",
        "senha": "senha123", "consentimentoLgpd": True
    })
    r = client.post("/auth/cadastro", json={
        "nome": "Duplicado 2", "email": "dup@teste.com",
        "senha": "outrasenha", "consentimentoLgpd": True
    })
    assert r.status_code == 409
    assert r.json()["error"] == "CONFLITO_DE_ESTADO"


def test_login_senha_incorreta_retorna_401(client):
    r = client.post("/auth/login", json={"email": "carlos@teste.com", "senha": "errada"})
    assert r.status_code == 401
    assert r.json()["error"] == "CREDENCIAIS_INVALIDAS"
