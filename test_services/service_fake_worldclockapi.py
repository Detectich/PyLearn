"""Управляемая замена WorldClockAPI. Локальный порт по умолчанию 16001."""

from datetime import datetime, timezone
from fastapi import FastAPI


def clock_payload(now):
    now = now.astimezone(timezone.utc)
    since_filetime_epoch = now - datetime(1601, 1, 1, tzinfo=timezone.utc)
    ticks = (
        since_filetime_epoch.days * 86400 + since_filetime_epoch.seconds
    ) * 10_000_000 + since_filetime_epoch.microseconds * 10
    return {
        "$id": "1",
        "currentDateTime": now.strftime("%Y-%m-%dT%H:%MZ"),
        "utcOffset": "00:00:00",
        "isDayLightSavingsTime": False,
        "dayOfTheWeek": now.strftime("%A"),
        "timeZoneName": "UTC",
        "currentFileTime": ticks,
        "ordinalDate": now.strftime("%Y-%j"),
        "serviceResponse": None,
    }


def create_app(now_provider=None):
    app = FastAPI()
    provider = now_provider or (lambda: datetime.now(timezone.utc))

    @app.get("/ping")
    def ping():
        return "PONG!"

    @app.get("/fake/worldclockapi/api/json/utc/now")
    def get_current_utc_time():
        return clock_payload(provider())

    return app


app = create_app()
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=16001)
