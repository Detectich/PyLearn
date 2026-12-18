import allure
import pytest

from constants.roles import Roles
from models.base_models import RegisterUserResponse

pytestmark = [pytest.mark.api, pytest.mark.integration, pytest.mark.regression]


@pytest.mark.parametrize("locator", ["id", "email"])
@allure.epic("Cinescope")
@allure.feature("User API")
@allure.title("Поиск созданного пользователя по {locator}")
def test_get_created_user(super_admin, common_user, locator):
    user = RegisterUserResponse.model_validate(
        super_admin.api.user_api.get_user_info(getattr(common_user, locator)).json()
    )
    assert str(user.id) == common_user.id
    assert user.email == common_user.email
    assert user.roles == [Roles.USER]
    assert user.verified is True
    assert user.banned is False


@allure.epic("Cinescope")
@allure.feature("User API")
@allure.title("Независимые сессии USER, ADMIN и SUPER_ADMIN")
def test_role_sessions_are_independent(common_user, admin_user, super_admin):
    users = [common_user, admin_user, super_admin]
    assert len({id(user.api.session) for user in users}) == len(users)
    assert len({user.id for user in users}) == len(users)
    for user in users:
        if Roles.ADMIN in user.roles:
            profile = user.api.user_api.get_user_info(user.id).json()
        else:
            profile = user.api.user_api.get_me().json()
        profile = RegisterUserResponse.model_validate(profile)
        assert str(profile.id) == user.id
        assert profile.roles == user.roles


@allure.epic("Cinescope")
@allure.feature("User API")
@allure.title("Поиск по ID и email возвращает одинаковую модель")
def test_user_lookup_models_are_equal(super_admin, common_user):
    by_id = RegisterUserResponse.model_validate(
        super_admin.api.user_api.get_user_info(common_user.id).json()
    )
    by_email = RegisterUserResponse.model_validate(
        super_admin.api.user_api.get_user_info(common_user.email).json()
    )
    assert by_id == by_email
