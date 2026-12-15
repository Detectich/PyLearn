import allure
import pytest

attempts = 0


@pytest.mark.flaky(reruns=1)
@allure.title("Детерминированный пример: первая попытка падает, вторая проходит")
def test_retry():
    global attempts
    attempts += 1
    with allure.step(f"Попытка {attempts}"):
        assert attempts == 2, "Учебная ошибка только первой попытки"
