"""Учебный TodayIsHoliday. Запуск: python -m test_services.service_what_is_today"""

from datetime import datetime
import re
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()
HOLIDAYS = {
    "01-01": "Новый год",
    "01-07": "Рождество Христово",
    "02-23": "День защитника Отечества",
    "03-08": "Международный женский день",
    "05-01": "Праздник Весны и Труда",
    "05-09": "День Победы",
    "06-12": "День России",
    "11-04": "День народного единства",
    "12-31": "Канун Нового года",
}
NO_HOLIDAY = "Сегодня нет праздников в России."


class DateTimeRequest(BaseModel):
    currentDateTime: str


@app.get("/ping")
def ping():
    return "PONG!"


@app.post("/what_is_today")
def what_is_today(request: DateTimeRequest):
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}Z", request.currentDateTime):
            raise ValueError("Invalid format")
        date = datetime.strptime(request.currentDateTime, "%Y-%m-%dT%H:%MZ")
    except ValueError as exc:
        raise HTTPException(
            400, "Некорректный формат даты. Используйте формат 'YYYY-MM-DDTHH:MMZ'."
        ) from exc
    return {"message": HOLIDAYS.get(date.strftime("%m-%d"), NO_HOLIDAY)}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=16002)
