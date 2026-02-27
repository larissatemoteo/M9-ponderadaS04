from __future__ import annotations


def test_rota_protegida_sem_token_retorna_401(client):
    response = client.get("/dados-fiscais")
    assert response.status_code == 401
    assert response.json()["error"] == "unauthorized"


def test_rota_protegida_sem_token_nao_expoe_dados(client):
    response = client.get("/dados-fiscais")
    body = response.json()
    assert response.status_code == 401
    assert "items" not in body
    assert "count" not in body


def test_rota_protegida_com_token_invalido_retorna_403(client):
    headers = {
        "account-key": "invalid-account-0001",
        "app-key": "invalid-app-0001",
    }
    response = client.get("/dados-fiscais", headers=headers)
    assert response.status_code == 403
    assert response.json()["error"] == "forbidden"


def test_rota_protegida_com_token_invalido_nao_expoe_dados(client):
    headers = {
        "account-key": "invalid-account-0001",
        "app-key": "invalid-app-0001",
    }
    response = client.get("/dados-fiscais", headers=headers)
    body = response.json()
    assert response.status_code == 403
    assert "items" not in body
    assert "count" not in body


def test_rota_protegida_com_token_valido_retorna_dados(client, seed_contas):
    headers = {
        "account-key": seed_contas[0]["account_key"],
        "app-key": seed_contas[0]["app_key"],
    }
    response = client.get("/dados-fiscais", headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert "items" in body
    assert body["count"] == 50
