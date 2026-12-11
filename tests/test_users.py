import pytest

from constants.roles import Roles


@pytest.mark.parametrize("locator", ["id", "email"])
def test_get_created_user(super_admin, common_user, locator):
    user = super_admin.api.user_api.get_user_info(getattr(common_user, locator)).json()
    assert user["id"] == common_user.id
    assert user["email"] == common_user.email
    assert user["roles"] == [Roles.USER.value]
    assert user["verified"] is True
    assert user["banned"] is False


def test_role_sessions_are_independent(common_user, admin_user, super_admin):
    users = [common_user, admin_user, super_admin]
    assert len({id(user.api.session) for user in users}) == len(users)
    assert len({user.id for user in users}) == len(users)
    for user in users:
        if Roles.ADMIN in user.roles:
            profile = user.api.user_api.get_user_info(user.id).json()
        else:
            profile = user.api.user_api.get_me().json()
        assert profile["id"] == user.id
        assert profile["roles"] == [role.value for role in user.roles]
