# ESM9-ponderadaS04


## Conteudo da entrega

- `docs/ponderada.md`
  - Documento principal da atividade (mapa dos drivers, estrategia/massa de testes e codificacao como documentacao).
- `src/dn2_dn3_api.py`
  - Implementacao em memoria de rotas para validar disponibilidade e seguranca.
- `src/seed_data.py`
  - Gerador da massa de testes (contas, dados fiscais e payloads maliciosos).
- `tests/`
  - Suite `pytest` com cenarios positivos e negativos para DN2 e DN3.
- `scripts/seed_dn2_dn3.py`
  - Script para gerar o arquivo `data/seed_dn2_dn3.json`.
- `scripts/load_test_dn2_k6.js`
  - Script de carga com `k6` para validar disponibilidade/latencia do DN2.

## Como executar

1. Criar ambiente virtual:

   `python3 -m venv .venv`

2. Ativar ambiente:

   `source .venv/bin/activate`

3. Instalar dependencias:

   `pip install -r requirements.txt`

4. Gerar seed:

   `python scripts/seed_dn2_dn3.py`

5. Executar testes:

   `pytest -q`

6. (Opcional) Executar teste de carga DN2 com `k6`:

   `k6 run scripts/load_test_dn2_k6.js`

   Se necessario, ajuste a URL alvo:

   `BASE_URL=http://localhost:8000 k6 run scripts/load_test_dn2_k6.js`