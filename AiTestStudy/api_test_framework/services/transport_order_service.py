from __future__ import annotations

from typing import Any

from core.client import OmsClient
from core.payload_builder import PayloadBuilder
from core.response_wrapper import ResponseWrapper
from data.factory.order_detail_factory import OrderDetailFactory


class TransportOrderService:
    MSG_TYPE = "OMS_TRANSPORT_DO"

    def __init__(self, client: OmsClient):
        self.client = client

    def create_order(
        self,
        template: str = "oms_transport_do_minimal.json",
        overrides: dict[str, Any] | None = None,
        detail_count: int | None = None,
        variables: dict[str, Any] | None = None,
        inject_defaults: bool = True,
    ) -> ResponseWrapper:
        content = PayloadBuilder.build_from_template(
            template_name=template,
            variables=variables,
            overrides=overrides,
            inject_defaults=inject_defaults,
        )

        if detail_count is not None:
            content = OrderDetailFactory.set_detail_count(content, detail_count)

        return self.client.post_transfer(self.MSG_TYPE, content)
