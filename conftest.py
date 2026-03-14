import os
import pytest
import yaml
import logging
from fixture.login_fbp import login
from data.GlobalData import GlobalData


def _load_accounts():
    config_path = os.path.join(os.path.dirname(__file__), 'configs', 'accounts.yaml')
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def _get_account(client_type, account_name='default'):
    return _load_accounts().get(client_type, {}).get(account_name, {})


def _build_headers(client, account_name):
    account = _get_account(client, account_name)
    cookies = login.login(
        client=client,
        dbtenantName=account['dbtenantName'],
        username=account['username'],
        password=account['password']
    )
    headers = GlobalData.headers.copy()
    if cookies:
        headers['Cookie'] = '; '.join([f'{k}={v}' for k, v in cookies.items()])
    return headers


@pytest.fixture(scope="session")
def login_agw():
    return _build_headers('agw', 'default')


@pytest.fixture(scope="session")
def login_pc():
    return _build_headers('pc', 'user1')


@pytest.fixture(scope="session")
def login_pc_user2():
    return _build_headers('pc', 'user2')


@pytest.fixture(scope="session")
def login_pc_user3():
    return _build_headers('pc', 'user3')


def pytest_addoption(parser):
    parser.addoption('--pc-account', action='store', default='user1')


@pytest.fixture(scope="session")
def login_pc_dynamic(request):
    account_name = request.config.getoption('--pc-account')
    return _build_headers('pc', account_name)
