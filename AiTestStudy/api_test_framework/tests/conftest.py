import os

import pytest

from core.client import OmsClient
from services.transport_order_service import TransportOrderService
from utils.case_loader import load_cases
from utils.config_loader import ConfigLoader
from utils.logger import setup_logging


def pytest_addoption(parser):
    parser.addoption("--env", action="store", default=None, help="测试环境: sit / uat")


@pytest.fixture(scope="session", autouse=True)
def _init_logging():
    setup_logging()


@pytest.fixture(scope="session")
def config(request):
    env = request.config.getoption("--env") or os.getenv("TEST_ENV", "sit")
    return ConfigLoader.load(env)


@pytest.fixture(scope="session")
def oms_client(config):
    client = OmsClient(
        base_url=config.base_url,
        transfer_path=config.oms.transfer_path,
        timeout=config.timeout,
    )
    yield client
    client.close()


@pytest.fixture
def order_service(oms_client):
    return TransportOrderService(oms_client)


@pytest.fixture
def transport_do_cases():
    return load_cases("transport_do_cases.yaml")
