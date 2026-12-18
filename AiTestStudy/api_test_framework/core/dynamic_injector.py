from __future__ import annotations

import copy
import time
import uuid
from datetime import datetime
from typing import Any


class DynamicInjector:
    @staticmethod
    def inject_oms_defaults(content: dict[str, Any]) -> dict[str, Any]:
        data = copy.deepcopy(content)
        now = datetime.now()
        timestamp = now.strftime("%Y%m%d%H%M%S")

        data["docId"] = str(uuid.uuid4())
        data["docDT"] = int(time.time() * 1000)

        order_infos = (
            data.get("data", {}).get("orderList", {}).get("orderInfo", [])
        )
        for order in order_infos:
            code = order.get("customerOrderCode", "")
            order["customerOrderCode"] = (
                code.replace("{{$timestamp}}", timestamp)
                .replace("{{timestamp}}", timestamp)
            )

        return data
