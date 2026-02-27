from __future__ import annotations


def test_feed_rejeita_limit_acima_do_maximo(client):
    response = client.get("/feed?limit=9999")
    assert response.status_code == 422
    assert "limit" in response.json()["detail"].lower()


def test_feed_rejeita_offset_negativo(client):
    response = client.get("/feed?limit=20&offset=-1")
    assert response.status_code == 422
    assert "offset" in response.json()["detail"].lower()


def test_busca_rejeita_payload_malicioso(client):
    payload = {"query": "' OR 1=1 --"}
    response = client.post("/busca", json=payload)
    assert response.status_code == 422
    assert "invalid" in response.json()["detail"].lower()


def test_busca_valida_retorna_lista_de_itens(client):
    response = client.post("/busca", json={"query": "NF-0001"})
    assert response.status_code == 200
    body = response.json()
    assert "items" in body
    assert isinstance(body["items"], list)
