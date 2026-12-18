from __future__ import annotations

import logging
import logging.config
from pathlib import Path

import yaml

from utils.config_loader import FRAMEWORK_ROOT


def setup_logging(config_path: Path | None = None) -> None:
    log_dir = FRAMEWORK_ROOT / "logs"
    log_dir.mkdir(exist_ok=True)

    path = config_path or FRAMEWORK_ROOT / "config" / "logging.yaml"
    if path.exists():
        with path.open(encoding="utf-8") as f:
            logging.config.dictConfig(yaml.safe_load(f))
    else:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
        )


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
