import allure
import pytest
from pytest_check import check

from constants.roles import Roles
from models.base_models import LoginResponse, RegisterUserResponse

pytestmark = [pytest.mark.api, pytest.mark.auth, pytest.mark.integration]


@allure.epic("Cinescope")
@allure.feature("Auth API")
@allure.story("Регистрация")
@allure.title("Регистрация пользователя с валидацией схемы")
@pytest.mark.smoke
def test_register_user(registered_user, test_user):
    registered_user.api.auth_api.authenticate(registered_user.creds)
    profile = RegisterUserResponse.model_validate(
        registered_user.api.user_api.get_me().json()
    )
    with allure.step("Сравнить независимые поля профиля"):
        check.equal(str(profile.id), registered_user.id)
        check.equal(profile.email, test_user.email)
        check.equal(profile.fullName, test_user.fullName)
        check.equal(profile.roles, [Roles.USER])
        check.is_true(profile.verified)
        check.is_false(profile.banned)


@allure.epic("Cinescope")
@allure.feature("Auth API")
@allure.story("Вход")
@allure.title("Вход зарегистрированного пользователя")
@pytest.mark.smoke
def test_login_user(registered_user):
    email, password = registered_user.creds
    login = LoginResponse.model_validate(
        registered_user.api.auth_api.login_user(
            {"email": email, "password": password}
        ).json()
    )
    assert login.accessToken
    assert login.user.email == registered_user.email


@allure.epic("Cinescope")
@allure.feature("Auth API")
@allure.story("Профиль")
@allure.title("Чтение собственного профиля USER")
def test_get_user_info(authenticated_user):
    profile = RegisterUserResponse.model_validate(
        authenticated_user.api.user_api.get_me().json()
    )
    assert str(profile.id) == authenticated_user.id
    assert profile.email == authenticated_user.email
