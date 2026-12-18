import pytest

from core.validator import Validator


@pytest.mark.slow
def test_transport_do_1000_details(order_service):
    resp = order_service.create_order(
        template="oms_transport_do_minimal.json",
        detail_count=1000,
    )
    Validator.assert_status_code(resp, 200)
    Validator.assert_response_time(resp, 120)
