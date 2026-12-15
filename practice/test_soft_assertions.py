import allure
import requests
from pytest_check import check
from clients.auth_api import AuthApi
from models.base_models import RegisterUserResponse, TestUser as RegistrationRequest


@allure.epic("Модуль 5")
@allure.feature("Soft assertions: намеренная ошибка")
@allure.title("Неверное имя не останавливает проверки email и роли")
@allure.severity(allure.severity_level.MINOR)
@allure.label("owner", "Detectich")
def test_soft_assertions_continue(mocker):
    # Мок стоит на HTTP-границе; клиент и модель ответа остаются настоящими.
    response = mocker.Mock(spec=requests.Response)
    response.status_code = 201
    response.json.return_value = {
        "id": "5e64067c-7ee6-41ec-ac50-0d56f4c27a5c",
        "fullName": "Actual Name",
        "email": "qa@example.com",
        "roles": ["USER"],
        "verified": True,
        "banned": False,
        "createdAt": "2025-01-01T00:00:00Z",
    }
    session = mocker.Mock(spec=requests.Session)
    session.request.return_value = response
    request = RegistrationRequest(
        email="qa@example.com",
        fullName="Actual Name",
        password="Synthetic1",
        passwordRepeat="Synthetic1",
    )
    with allure.step("Зарегистрировать пользователя через клиент с мокированным HTTP"):
        profile = RegisterUserResponse.model_validate(
            AuthApi(session).register_user(request).json()
        )
        session.request.assert_called_once()
    # Each check has its own context. Allure sees the exception before check suppresses it.
    with check:
        with allure.step("Заведомо неверное ожидаемое имя"):
            assert profile.fullName == "Wrong Name"
    with check:
        with allure.step("Email проверяется после ошибки имени"):
            assert profile.email == "qa@example.com"
    with check:
        with allure.step("Роль также проверяется после ошибки"):
            assert profile.roles == ["USER"]
    allure.attach(
        "reached-after-failure", "Достигнут конец теста", allure.attachment_type.TEXT
    )
