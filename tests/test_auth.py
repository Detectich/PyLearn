from constants.roles import Roles


def test_register_user(registered_user, test_user):
    assert registered_user.id
    assert registered_user.email == test_user["email"]
    assert registered_user.roles == [Roles.USER]


def test_login_user(registered_user):
    email, password = registered_user.creds
    login = registered_user.api.auth_api.login_user({"email": email, "password": password}).json()
    assert login["accessToken"]
    assert login["user"]["email"] == registered_user.email


def test_get_user_info(authenticated_user):
    user = authenticated_user.api.user_api.get_me().json()
    assert user["id"] == authenticated_user.id
    assert user["email"] == authenticated_user.email
