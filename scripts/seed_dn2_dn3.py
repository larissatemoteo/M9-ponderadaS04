"""Generate test seed data for DN2/DN3 activity."""

from __future__ import annotations

import json
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.seed_data import SeedConfig, build_seed_data


def main() -> None:
    output = PROJECT_ROOT / "data" / "seed_dn2_dn3.json"

    payload = build_seed_data(SeedConfig())
    output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Seed gerado em: {output}")


if __name__ == "__main__":
    main()