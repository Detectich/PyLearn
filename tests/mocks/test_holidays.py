from datetime import datetime, timezone
from uuid import uuid4
import allure
import pytest
import requests
from models.clock_models import WorldClockResponse
from test_services import holiday_client
from test_services.service_fake_worldclockapi import clock_payload
from test_services.service_what_is_today import NO_HOLIDAY

pytestmark = [pytest.mark.mocks, pytest.mark.integration]


@allure.epic("Модуль 5")
@allure.feature("Mock, Stub, Fake, WireMock")
class TestHolidays:
    @pytest.mark.parametrize(
        "date,message",
        [
            ("2025-01-01T00:00Z", "Новый год"),
            ("2025-05-09T00:00Z", "День Победы"),
            ("2025-03-08T00:00Z", "Международный женский день"),
            ("2025-02-13T23:59Z", NO_HOLIDAY),
        ],
        ids=["new-year", "victory-day", "womens-day", "ordinary-day"],
    )
    def test_controlled_dates(self, holiday_url, date, message):
        response = requests.post(
            holiday_url + "/what_is_today", json={"currentDateTime": date}, timeout=5
        )
        assert response.status_code == 200
        assert response.json()["message"] == message

    @pytest.mark.parametrize("date", ["invalid", "2025-02-30T00:00Z", "2025-01-01"])
    def test_invalid_date(self, holiday_url, date):
        response = requests.post(
            holiday_url + "/what_is_today", json={"currentDateTime": date}, timeout=5
        )
        assert response.status_code == 400

    @allure.title("Mock возвращает 1 января и проверяет единственный вызов зависимости")
    def test_mock_clock(self, mocker, holiday_url):
        clock = WorldClockResponse.model_validate(
            clock_payload(datetime(2025, 1, 1, tzinfo=timezone.utc))
        )
        mocked = mocker.patch(
            "test_services.holiday_client.get_worldclockapi_time", return_value=clock
        )
        assert holiday_client.holiday_from_clock(holiday_url).message == "Новый год"
        mocked.assert_called_once_with(holiday_client.WORLD_CLOCK_URL)

    @allure.title("Stub подменяет дату на 9 мая")
    def test_stub_clock(self, monkeypatch, holiday_url):
        def stub(url):
            return WorldClockResponse.model_validate(
                clock_payload(datetime(2025, 5, 9, tzinfo=timezone.utc))
            )

        monkeypatch.setattr(holiday_client, "get_worldclockapi_time", stub)
        assert holiday_client.holiday_from_clock(holiday_url).message == "День Победы"

    @allure.title("Fake WorldClockAPI работает по настоящему локальному HTTP")
    def test_fake_clock(self, holiday_url, fake_clock_url):
        url = fake_clock_url + "/fake/worldclockapi/api/json/utc/now"
        clock = holiday_client.get_worldclockapi_time(url)
        assert clock.currentDateTime == "2025-02-13T12:30Z"
        assert clock.currentFileTime > 116444736000000000  # epoch is 1601, not 1970
        assert holiday_client.holiday_from_clock(holiday_url, url).message == NO_HOLIDAY

    @allure.title("При сбое часов запрос к TodayIsHoliday не отправляется")
    def test_dependency_failure(self, mocker, holiday_url):
        clock = mocker.patch(
            "test_services.holiday_client.get_worldclockapi_time",
            side_effect=requests.Timeout("simulated"),
        )
        post = mocker.patch("test_services.holiday_client.requests.post")
        with pytest.raises(requests.Timeout):
            holiday_client.holiday_from_clock(holiday_url)
        clock.assert_called_once()
        post.assert_not_called()

    @allure.title("Неполный ответ часов отвергается до вызова сервиса праздников")
    def test_malformed_clock(self, mocker, holiday_url):
        from pydantic import ValidationError

        response = mocker.Mock()
        response.json.return_value = {"$id": "1"}
        mocker.patch("test_services.holiday_client.requests.get", return_value=response)
        post = mocker.patch("test_services.holiday_client.requests.post")
        with pytest.raises(ValidationError) as error:
            holiday_client.holiday_from_clock(holiday_url)
        assert ("currentDateTime",) in [item["loc"] for item in error.value.errors()]
        post.assert_not_called()

    @pytest.mark.wiremock
    @allure.title("Настоящий WireMock: погода 25 градусов")
    def test_wiremock_weather(self, wiremock_mapping, wiremock_url):
        path = "/gismeteo/get/weather?case=" + uuid4().hex
        url = wiremock_mapping(path, {"temperature": 25})
        response = requests.get(url, timeout=5)
        assert response.status_code == 200 and response.json() == {"temperature": 25}
        count = requests.post(
            wiremock_url + "/__admin/requests/count",
            json={"method": "GET", "url": path},
            timeout=5,
        )
        assert count.json()["count"] == 1

    @pytest.mark.wiremock
    @allure.title("Настоящий WireMock: ответ часов 8 марта проходит весь сценарий")
    def test_wiremock_clock(self, wiremock_mapping, holiday_url):
        path = "/wire/mock/api/json/utc/now?case=" + uuid4().hex
        url = wiremock_mapping(
            path, clock_payload(datetime(2025, 3, 8, tzinfo=timezone.utc))
        )
        assert (
            holiday_client.holiday_from_clock(holiday_url, url).message
            == "Международный женский день"
        )
