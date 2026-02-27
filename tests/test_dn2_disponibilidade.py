from __future__ import annotations


def test_saude_api_mantem_disponibilidade_minima_99_9(client):
    total_checks = 250
    success = 0
    latencies_ms = []

    for _ in range(total_checks):
        response = client.get("/health")
        if response.status_code == 200:
            success += 1
        latencies_ms.append(response.json()["latency_ms"])

    availability = success / total_checks
    sorted_latency = sorted(latencies_ms)
    p95_index = int(len(sorted_latency) * 0.95) - 1
    p95 = sorted_latency[max(p95_index, 0)]

    assert availability >= 0.999
    assert p95 < 200


def test_feed_retorna_maximo_20_registros(client):
    response = client.get("/feed?limit=20&offset=0")
    assert response.status_code == 200
    body = response.json()
    assert "items" in body
    assert len(body["items"]) <= 20
