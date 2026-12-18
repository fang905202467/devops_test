from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from utils.config_loader import FRAMEWORK_ROOT

CASES_DIR = FRAMEWORK_ROOT / "data" / "cases"


def load_cases(filename: str) -> list[dict[str, Any]]:
    path = CASES_DIR / filename
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data.get("cases", [])
