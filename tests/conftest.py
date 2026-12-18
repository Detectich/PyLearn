import os
from contextlib import ExitStack

import pytest
import requests

from clients.api_manager import ApiManager
from constants.roles import Roles
from data.user_data import creation_data, registration_data
from entities.user import User
from models.base_models import LoginResponse, RegisterUserResponse, TestUser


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
def test_user() -> TestUser:
    return registration_data()


@pytest.fixture
def creation_user_data(test_user: TestUser) -> TestUser:
    return test_user.model_copy(update={"verified": True, "banned": False})


@pytest.fixture
def registered_user(api_manager, test_user: TestUser):
    raw = api_manager.auth_api.register_user(test_user).json()

    def cleanup():
        api_manager.auth_api.authenticate((test_user.email, test_user.password))
        api_manager.user_api.delete_user(raw["id"])

    with ExitStack() as users:
        users.callback(cleanup)
        profile = RegisterUserResponse.model_validate(raw)
        yield User(
            profile.email,
            test_user.password,
            profile.roles,
            api_manager,
            str(profile.id),
        )


@pytest.fixture
def authenticated_user(registered_user):
    registered_user.api.auth_api.authenticate(registered_user.creds)
    return registered_user


@pytest.fixture(scope="session")
def super_admin():
    # One identity owns one session; USER/ADMIN sessions are still independent.
    manager = ApiManager(requests.Session())
    try:
        token = os.getenv("CINESCOPE_TOKEN")
        email = os.getenv("CINESCOPE_EMAIL")
        password = os.getenv("CINESCOPE_PASSWORD", "")
        if token:
            manager.session.headers["Authorization"] = f"Bearer {token}"
        else:
            if not email or not password:
                pytest.fail(
                    "Set CINESCOPE_EMAIL and CINESCOPE_PASSWORD or CINESCOPE_TOKEN in .env"
                )
            manager.auth_api.authenticate((email, password))
        profile = RegisterUserResponse.model_validate(manager.user_api.get_me().json())
        assert Roles.SUPER_ADMIN in profile.roles, "A SUPER_ADMIN account is required"
        yield User(profile.email, password, profile.roles, manager, str(profile.id))
    finally:
        manager.close_session()


@pytest.fixture
def user_factory(user_session, super_admin):
    def cleanup(user_id):
        response = super_admin.api.user_api.delete_user(user_id, expected_status=None)
        assert response.status_code in (200, 404), (user_id, response.status_code)

    with ExitStack() as users:

        def create_user(role=Roles.USER, data=None):
            data = creation_data() if data is None else data.model_copy()
            raw = super_admin.api.user_api.create_user(data).json()
            users.callback(cleanup, raw["id"])
            profile = RegisterUserResponse.model_validate(raw)
            # POST /user creates USER; PATCH /user/{id} assigns other roles.
            if profile.roles != [role]:
                super_admin.api.user_api.update_user(
                    str(profile.id),
                    {
                        "roles": [role.value],
                        "verified": True,
                        "banned": False,
                    },
                )
            user = User(
                data.email, data.password, [role], user_session(), str(profile.id)
            )
            login = user.api.auth_api.authenticate(user.creds)
            actual = LoginResponse.model_validate(login).user
            assert str(actual.id) == user.id
            assert actual.roles == [role]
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
