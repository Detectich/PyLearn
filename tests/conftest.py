import os
from contextlib import ExitStack

import pytest
import requests

from clients.api_manager import ApiManager
from constants.roles import Roles
from data.user_data import creation_data, registration_data
from entities.user import User


@pytest.fixture
def user_session():
    with ExitStack() as sessions:
        def create_session():
            manager = ApiManager(requests.Session())
            sessions.callback(manager.close_session)
            return manager

        yield create_session


@pytest.fixture
def api_manager(user_session):
    return user_session()


@pytest.fixture
def test_user():
    return registration_data()


@pytest.fixture
def creation_user_data():
    return creation_data()


@pytest.fixture
def registered_user(api_manager, test_user):
    profile = api_manager.auth_api.register_user(test_user).json()
    user = User(
        profile["email"], test_user["password"],
        [Roles(role) for role in profile["roles"]], api_manager, profile["id"],
    )
    yield user
    user.api.auth_api.authenticate(user.creds)
    user.api.user_api.delete_user(user.id)


@pytest.fixture
def authenticated_user(registered_user):
    registered_user.api.auth_api.authenticate(registered_user.creds)
    return registered_user


@pytest.fixture
def super_admin(user_session):
    manager = user_session()
    token = os.getenv("CINESCOPE_TOKEN")
    email = os.getenv("CINESCOPE_EMAIL")
    password = os.getenv("CINESCOPE_PASSWORD", "")
    if token:
        manager.session.headers["Authorization"] = f"Bearer {token}"
    else:
        if not email or not password:
            pytest.fail("Set CINESCOPE_EMAIL and CINESCOPE_PASSWORD or CINESCOPE_TOKEN in .env")
        manager.auth_api.authenticate((email, password))
    profile = manager.user_api.get_me().json()
    assert Roles.SUPER_ADMIN.value in profile["roles"], "A SUPER_ADMIN account is required"
    return User(
        profile["email"], password, [Roles(role) for role in profile["roles"]],
        manager, profile["id"],
    )


@pytest.fixture
def user_factory(user_session, super_admin):
    def cleanup(user_id):
        response = super_admin.api.user_api.delete_user(user_id, expected_status=None)
        assert response.status_code in (200, 404), (user_id, response.status_code)

    with ExitStack() as users:
        def create_user(role=Roles.USER, data=None):
            data = creation_data() if data is None else data.copy()
            profile = super_admin.api.user_api.create_user(data).json()
            users.callback(cleanup, profile["id"])
            # POST /user creates USER; PATCH /user/{id} assigns other roles.
            if profile["roles"] != [role.value]:
                super_admin.api.user_api.update_user(profile["id"], {
                    "roles": [role.value], "verified": True, "banned": False,
                })
            user = User(data["email"], data["password"], [role], user_session(), profile["id"])
            login = user.api.auth_api.authenticate(user.creds)
            actual = login["user"]
            assert actual["id"] == user.id
            assert actual["roles"] == [role.value]
            return user

        yield create_user


@pytest.fixture
def common_user(user_factory, creation_user_data):
    return user_factory(Roles.USER, creation_user_data)


@pytest.fixture
def admin_user(user_factory):
    return user_factory(Roles.ADMIN)


@pytest.fixture
def role_user(request):
    fixture_names = {
        Roles.USER: "common_user",
        Roles.ADMIN: "admin_user",
        Roles.SUPER_ADMIN: "super_admin",
    }
    return request.getfixturevalue(fixture_names[request.param])
