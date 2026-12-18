from __future__ import annotations

import json
import time
from typing import Any

import requests


class ResponseWrapper:
    def __init__(self, response: requests.Response, request_msg_type: str | None = None):
        self._response = response
        self.request_msg_type = request_msg_type

    @property
    def status_code(self) -> int:
        return self._response.status_code

    @property
    def text(self) -> str:
        return self._response.text

    @property
    def elapsed(self) -> float:
        return self._response.elapsed.total_seconds()

    @property
    def headers(self) -> dict[str, str]:
        return dict(self._response.headers)

    def json(self) -> Any:
        return self._response.json()

    def save_debug_artifacts(self, log_dir: str, prefix: str) -> None:
        from pathlib import Path

        path = Path(log_dir)
        path.mkdir(parents=True, exist_ok=True)
        ts = int(time.time())
        (path / f"{prefix}_{ts}_response.txt").write_text(self.text, encoding="utf-8")
