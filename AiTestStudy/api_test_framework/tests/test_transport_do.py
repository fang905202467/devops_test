import pytest

try:
    import allure
except ImportError:  # pragma: no cover
    allure = None

from core.validator import Validator
from utils.case_loader import load_cases

CASES = load_cases("transport_do_cases.yaml")


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["name"])
def test_transport_do(order_service, case):
    if allure:
        allure.dynamic.title(case["name"])

    resp = order_service.create_order(
        template=case.get("template", "oms_transport_do_minimal.json"),
        overrides=case.get("overrides"),
        detail_count=case.get("detail_count"),
    )

    expect = case.get("expect", {})
    Validator.assert_status_code(resp, expect.get("status_code", 200))

    if "response_time_max" in expect:
        Validator.assert_response_time(resp, expect["response_time_max"])

    for rule in expect.get("json_path", []):
        Validator.assert_json_path(resp, rule["path"], rule["value"])

    if expect.get("business_success"):
        Validator.assert_business_success(resp)
