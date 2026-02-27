# **Atividade Ponderada 1 - DN2 e DN3**

Este repositorio documenta uma API fiscal com foco em dois direcionadores de negocio retirados do projeto do Grupo 01 em parceria com a ASIS:

- `DN2`: disponibilidade de servico em periodos criticos.
- `DN3`: seguranca e isolamento de dados por autenticacao obrigatoria.

O objetivo e transformar expectativa de negocio em validacao automatizada com criterio objetivo de aprovacao.


## **1. Mapa do Business Drivers**

### DN2 - Disponibilidade de servico

| Campo | Mapeamento para o contexto da aplicacao |
|---|---|
| Definicao | A API precisa permanecer acessivel durante toda a janela de monitoramento, com baixa latencia e sem erros 5xx/timeout. |
| Impacto | Se a disponibilidade falhar em periodo fiscal critico, clientes nao conseguem consultar dados, gerando atraso operacional e abertura de chamados. |
| O que testar | Health checks periodicos em janela normal e critica, medindo `status_code`, tempo de resposta e taxa de falha. |
| Metrica de sucesso | `availability >= 99.9%`, `failed_checks = 0` em janela critica e `p95_latency_ms < 200` por lote de 20 requisicoes. |

### DN3 - Seguranca e isolamento de dados

| Campo | Mapeamento para o contexto da aplicacao |
|---|---|
| Definicao | Toda requisicao deve validar `account-key` e `app-key`; sem credenciais validas, a API bloqueia o acesso e nao expõe dados. |
| Impacto | Se esse controle falhar, ocorre risco de vazamento de dados fiscais e impacto legal/reputacional para o negocio. |
| O que testar | Cenarios com token valido/invalido/ausente, tentativa de bypass por headers manipulados e payload malicioso. |
| Metrica de sucesso | 100% dos cenarios indevidos bloqueados com `401/403`, `data_exposed = false` e nenhuma resposta com dados sensiveis sem autenticacao valida. |


## **2. Estrategia e Massa de Testes**

### 2.1 Estrategia de execucao

- `pytest`: testes unitarios e de integracao para validar regra funcional.
- `pytest + fixtures`: montagem de estado previsivel e reproducivel antes de cada suite.
- `JMeter` (ou `k6`): teste de carga para volumetria e latencia do DN2.
- Script de carga versionado: `scripts/load_test_dn2_k6.js` com threshold `p95 < 200ms` e taxa de falha `< 0.1%`.
- Camadas validadas:
  - disponibilidade (timeouts, erros 5xx, latencia por percentil);
  - protecao de autenticacao (bloqueio 401/403);
  - protecao de entrada (payload malicioso e limites de paginação).

### 2.2 Massa de testes (seed)

Para tornar o teste realista, a base de homologacao recebe volume antes da execucao:

- `1.000` contas validas com combinacoes de `account-key`/`app-key`;
- `5.000` registros fiscais para paginação e consulta;
- `200` registros marcados como sensiveis para validar nao exposicao sem token valido;
- massa invalida controlada:
  - `200` chaves invalidas;
  - `100` payloads maliciosos (SQL injection, XSS, command/path traversal);
  - combinacoes de `limit` fora de faixa (`0`, `-1`, `501`, `9999`).

Exemplo de estrategia de seed:

1. limpar schema de teste;
2. executar script `seed_dn2_dn3.py`;
3. rodar fixtures (`seed_contas`, `seed_dados_fiscais`, `seed_payloads_maliciosos`);
4. iniciar suite `pytest` e testes de carga;
5. consolidar resultado em relatorio JSON.



## **3. Codificacao como Documentacao de Testes**

### 3.1 Nomenclatura descritiva

Os nomes dos testes explicam a regra de negocio validada:

- `test_feed_retorna_maximo_20_registros`
- `test_saude_api_mantem_disponibilidade_minima_99_9`
- `test_busca_rejeita_payload_malicioso`
- `test_rota_protegida_sem_token_retorna_401`

### 3.2 Asserts claros

Cada teste valida explicitamente status code e estrutura da resposta:

```python
def test_feed_retorna_maximo_20_registros(client):
    response = client.get("/feed?limit=20&offset=0")
    assert response.status_code == 200
    body = response.json()
    assert "items" in body
    assert len(body["items"]) <= 20
```

```python
def test_rota_protegida_sem_token_retorna_401(client):
    response = client.get("/dados-fiscais")
    assert response.status_code == 401
    assert response.json()["error"] == "unauthorized"
```

### 3.3 Testes de falha (o que nao deve funcionar)

```python
def test_feed_rejeita_limit_acima_do_maximo(client):
    response = client.get("/feed?limit=9999")
    assert response.status_code == 422
    assert "limit" in response.json()["detail"].lower()
```

```python
def test_busca_rejeita_payload_malicioso(client):
    payload = {"query": "' OR 1=1 --"}
    response = client.post("/busca", json=payload)
    assert response.status_code in (400, 422)
    assert "invalid" in response.json()["detail"].lower()
```

### 3.4 Criterio final de aceite

A entrega e considerada aprovada quando:

1. DN2 atinge disponibilidade minima definida sem degradacao relevante de latencia.
2. DN3 bloqueia 100% dos acessos indevidos e nao expõe dados sensiveis.
3. Os testes automatizados, com nomes e asserts legiveis, permitem auditoria tecnica sem depender de explicacao adicional.