from pydantic import BaseModel, ConfigDict, Field


class WorldClockResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    id: str = Field(alias="$id")
    currentDateTime: str
    utcOffset: str
    isDayLightSavingsTime: bool
    dayOfTheWeek: str
    timeZoneName: str
    currentFileTime: int
    ordinalDate: str
    serviceResponse: None


class WhatIsTodayResponse(BaseModel):
    message: str
