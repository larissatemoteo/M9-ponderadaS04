"""Seed helpers for DN2/DN3 tests."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SeedConfig:
    accounts: int = 1000
    fiscal_records: int = 5000
    sensitive_records: int = 200
    invalid_keys: int = 200
    malicious_payloads: int = 100


def build_seed_data(config: SeedConfig | None = None) -> dict[str, Any]:
    """Builds deterministic seed data for tests and local execution."""
    cfg = config or SeedConfig()

    valid_credentials = []
    for idx in range(cfg.accounts):
        valid_credentials.append(
            {
                "account_key": f"account-{idx:04d}",
                "app_key": f"app-{idx:04d}",
            }
        )

    fiscal_items = []
    for idx in range(cfg.fiscal_records):
        fiscal_items.append(
            {
                "id": idx + 1,
                "invoice_number": f"NF-{idx + 1:06d}",
                "company_id": f"CNPJ-{idx % 1000:04d}",
                "amount": float((idx % 300) + 10),
                "sensitive": idx < cfg.sensitive_records,
            }
        )

    invalid_pairs = []
    for idx in range(cfg.invalid_keys):
        invalid_pairs.append(
            {
                "account_key": f"invalid-account-{idx:04d}",
                "app_key": f"invalid-app-{idx:04d}",
            }
        )

    malicious_samples = [
        {"query": "' OR 1=1 --"},
        {"query": "<script>alert(1)</script>"},
        {"query": "../../etc/passwd"},
        {"query": "cat /etc/shadow"},
    ]
    while len(malicious_samples) < cfg.malicious_payloads:
        idx = len(malicious_samples)
        malicious_samples.append({"query": f"' UNION SELECT secret_{idx} --"})

    return {
        "valid_credentials": valid_credentials,
        "fiscal_items": fiscal_items,
        "invalid_credentials": invalid_pairs,
        "malicious_payloads": malicious_samples,
    }
