from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


# CT14 — Solicitar pagamento sem autenticação
def test_solicitar_pagamento_sem_token():
    response = client.post("/pagamentos/solicitar", json={
        "pedido_id": "00000000-0000-0000-0000-000000000001",
        "metodo": "pix"
    })
    assert response.status_code == 401


# CT15 — Pagamento para pedido inexistente
def test_solicitar_pagamento_pedido_inexistente():
    from app.auth import criar_token
    token = criar_token({"sub": "00000000-0000-0000-0000-000000000001", "perfil": "cliente"})

    response = client.post("/pagamentos/solicitar", json={
        "pedido_id": "00000000-0000-0000-0000-000000000999",
        "metodo": "pix"
    }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404


# CT16 — Confirmar pagamento inexistente
def test_confirmar_pagamento_inexistente():
    response = client.patch(
        "/pagamentos/00000000-0000-0000-0000-000000000999/confirmar",
        json={"status": "aprovado"}
    )
    assert response.status_code == 404
