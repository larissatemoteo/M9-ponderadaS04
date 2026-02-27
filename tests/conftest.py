from __future__ import annotations

import pytest

from src.dn2_dn3_api import Dn2Dn3Api
from src.seed_data import build_seed_data
from src.test_client import ApiTestClient


@pytest.fixture
def seed_payload() -> dict:
    return build_seed_data()


@pytest.fixture
def seed_contas(seed_payload: dict) -> list[dict]:
    return seed_payload["valid_credentials"]


@pytest.fixture
def seed_dados_fiscais(seed_payload: dict) -> list[dict]:
    return seed_payload["fiscal_items"]


@pytest.fixture
def seed_payloads_maliciosos(seed_payload: dict) -> list[dict]:
    return seed_payload["malicious_payloads"]


@pytest.fixture
def api(seed_payload: dict) -> Dn2Dn3Api:
    instance = Dn2Dn3Api()
    instance.seed(seed_payload)
    return instance


@pytest.fixture
def client(api: Dn2Dn3Api) -> ApiTestClient:
    return ApiTestClient(api)
