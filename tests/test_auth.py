def test_register_user(api_manager, test_user):
    user = api_manager.auth_api.register_user(test_user).json()
    assert user["email"] == test_user["email"]
    assert user["id"] and "USER" in user["roles"]


def test_login_user(api_manager, registered_user):
    credentials = {key: registered_user[key] for key in ("email", "password")}
    login = api_manager.auth_api.login_user(credentials).json()
    assert login["accessToken"]
    assert login["user"]["email"] == registered_user["email"]


def test_get_user_info(api_manager, authenticated_user):
    user = api_manager.user_api.get_user_info(authenticated_user["id"]).json()
    assert user["id"] == authenticated_user["id"]
    assert user["email"] == authenticated_user["email"]
