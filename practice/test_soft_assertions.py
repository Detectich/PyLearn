import allure
from pytest_check import check


@allure.epic("Модуль 5")
@allure.feature("Soft assertions: намеренная ошибка")
@allure.title("Неверное имя не останавливает проверки email и роли")
def test_soft_assertions_continue():
    # Только синтетические данные; пример не обращается к учебному API.
    profile = {"fullName": "Actual Name", "email": "qa@example.com", "roles": ["USER"]}
    # Each check has its own context. Allure sees the exception before check suppresses it.
    with check:
        with allure.step("Заведомо неверное ожидаемое имя"):
            assert profile["fullName"] == "Wrong Name"
    with check:
        with allure.step("Email проверяется после ошибки имени"):
            assert profile["email"] == "qa@example.com"
    with check:
        with allure.step("Роль также проверяется после ошибки"):
            assert profile["roles"] == ["USER"]
    allure.attach(
        "reached-after-failure", "Достигнут конец теста", allure.attachment_type.TEXT
    )
