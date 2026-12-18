"""Quick manual run script — equivalent to oms_request.py using the framework."""
from services.transport_order_service import TransportOrderService
from core.client import OmsClient
from utils.config_loader import ConfigLoader

if __name__ == "__main__":
    config = ConfigLoader.load()
    client = OmsClient(config.base_url, config.oms.transfer_path, config.timeout)
    service = TransportOrderService(client)

    resp = service.create_order(
        template="oms_transport_do_minimal.json",
        detail_count=1,
    )
    print(f"HTTP {resp.status_code}")
    print(resp.text)
    client.close()
