from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml

FRAMEWORK_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = FRAMEWORK_ROOT / "config"


@dataclass
class RetryConfig:
    times: int = 2
    interval: int = 3


@dataclass
class OmsConfig:
    transfer_path: str = "/oms/transfer/pre"
    default_sender_id: str = "JUSLINK"
    default_receiver_id: str = "IDEAS2"


@dataclass
class LoggingConfig:
    level: str = "INFO"
    file: str = "logs/api_test.log"


@dataclass
class Config:
    env: str = "sit"
    base_url: str = ""
    timeout: int = 120
    retry: RetryConfig = field(default_factory=RetryConfig)
    oms: OmsConfig = field(default_factory=OmsConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)

    @property
    def transfer_url(self) -> str:
        return f"{self.base_url.rstrip('/')}{self.oms.transfer_path}"


class ConfigLoader:
    @staticmethod
    def load(env: str | None = None) -> Config:
        env_name = env or os.getenv("TEST_ENV", "sit")
        config_path = CONFIG_DIR / f"{env_name}.yaml"
        if not config_path.exists():
            raise FileNotFoundError(f"Config not found: {config_path}")

        with config_path.open(encoding="utf-8") as f:
            raw = yaml.safe_load(f)

        return Config(
            env=raw.get("env", env_name),
            base_url=raw["base_url"],
            timeout=raw.get("timeout", 120),
            retry=RetryConfig(**raw.get("retry", {})),
            oms=OmsConfig(**raw.get("oms", {})),
            logging=LoggingConfig(**raw.get("logging", {})),
        )
