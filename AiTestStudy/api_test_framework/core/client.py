from __future__ import annotations

import json
from typing import Any

import requests

from core.payload_builder import PayloadBuilder
from core.response_wrapper import ResponseWrapper
from utils.logger import get_logger

logger = get_logger(__name__)


class OmsClient:
    def __init__(self, base_url: str, transfer_path: str = "/oms/transfer/pre", timeout: int = 120):
        self.base_url = base_url.rstrip("/")
        self.transfer_path = transfer_path
        self.timeout = timeout
        self.session = requests.Session()

    @property
    def transfer_url(self) -> str:
        return f"{self.base_url}{self.transfer_path}"

    def post_transfer(self, msg_type: str, content: dict[str, Any]) -> ResponseWrapper:
        form_body = PayloadBuilder.to_form_body(msg_type, content)
        headers = {"Content-Type": "application/x-www-form-urlencoded"}

        logger.info("POST %s msgType=%s content_size=%d bytes", self.transfer_url, msg_type, len(form_body))

        response = self.session.post(
            self.transfer_url,
            headers=headers,
            data=form_body,
            timeout=self.timeout,
        )

        wrapper = ResponseWrapper(response, request_msg_type=msg_type)
        logger.info(
            "Response status=%s elapsed=%.2fs body_size=%d",
            wrapper.status_code,
            wrapper.elapsed,
            len(wrapper.text),
        )
        return wrapper

    def close(self) -> None:
        self.session.close()
