import requests
from models.clock_models import WorldClockResponse, WhatIsTodayResponse

WORLD_CLOCK_URL = "http://worldclockapi.com/api/json/utc/now"


def get_worldclockapi_time(url=WORLD_CLOCK_URL):
    response = requests.get(url, timeout=(5, 10))
    response.raise_for_status()
    return WorldClockResponse.model_validate(response.json())


def holiday_from_clock(holiday_url, clock_url=WORLD_CLOCK_URL):
    clock = get_worldclockapi_time(clock_url)
    response = requests.post(
        holiday_url + "/what_is_today",
        json={"currentDateTime": clock.currentDateTime},
        timeout=(5, 10),
    )
    response.raise_for_status()
    return WhatIsTodayResponse.model_validate(response.json())
