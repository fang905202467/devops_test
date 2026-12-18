from __future__ import annotations

import copy
from typing import Any

SUPPLIERS = [
    "4403721588833267712",
    "4403721588833267713",
    "4403721588833267714",
]
LOGISTICS_ATTRS = [
    "Reimburse-客户付款-BU垫付",
    "Reimburse-客户付款-客户自付",
    "Prepaid-预付",
]
GIN_BASE = 111100


class OrderDetailFactory:
    @staticmethod
    def set_detail_count(content: dict[str, Any], count: int) -> dict[str, Any]:
        data = copy.deepcopy(content)
        order = data["data"]["orderList"]["orderInfo"][0]
        template_detail = order["orderDetailList"]["orderDetail"][0]

        details = []
        total_gross = 0
        total_volume = 0
        total_cartons = 0
        total_pallets = 0

        for i in range(1, count + 1):
            qty = 20 + (i % 11)
            gross = qty
            volume = qty * 1_000_000
            cartons = qty
            pallets = max(1, qty // 2)

            detail = copy.deepcopy(template_detail)
            detail["lineNo"] = str(i * 10)
            detail["itemNo"] = f"DO-0625-A{i:04d}"
            detail["itemName"] = f"DOOA{i:04d}"
            detail["quantity"] = qty
            detail["grossWeight"] = gross
            detail["volume"] = volume
            detail["totalCartons"] = cartons
            detail["totalPallets"] = pallets
            detail["invoiceNo"] = str(20 + (i % 10))
            detail["saleOrderCode"] = f"khly0625{i:04d}"
            detail["remark"] = f"明细行{i}备注" if i % 50 == 0 else ""

            for field in detail["extendFields"]["extendField"]:
                if field["fieldName"] == "ginNo":
                    field["fieldValue"] = f"G{GIN_BASE + i}"
                elif field["fieldName"] == "materialSupplier":
                    field["fieldValue"] = SUPPLIERS[i % len(SUPPLIERS)]
                elif field["fieldName"] == "logisticsCostAttr":
                    field["fieldValue"] = LOGISTICS_ATTRS[i % len(LOGISTICS_ATTRS)]

            details.append(detail)
            total_gross += gross
            total_volume += volume
            total_cartons += cartons
            total_pallets += pallets

        order["orderDetailList"]["orderDetail"] = details
        order["totalGrossWeight"] = total_gross
        order["totalVolume"] = total_volume
        order["wholeCartonNum"] = total_cartons
        order["wholePalletNum"] = total_pallets
        return data
