import pytest
import requests

from clients.api_manager import ApiManager
from data.user_data import registration_data


@pytest.fixture
def api_manager():
    with requests.Session() as session:
        yield ApiManager(session)


@pytest.fixture
def test_user():
    return registration_data()


@pytest.fixture
def registered_user(api_manager, test_user):
    user = api_manager.auth_api.register_user(test_user).json()
    return {**test_user, "id": user["id"]}


@pytest.fixture
def authenticated_user(api_manager, registered_user):
    api_manager.auth_api.authenticate((registered_user["email"], registered_user["password"]))
    return registered_user
