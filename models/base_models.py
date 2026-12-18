from datetime import datetime
from typing import ClassVar, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, field_validator

from constants.roles import Roles

EMAIL_PATTERN = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"


class TestUser(BaseModel):
    __test__: ClassVar[bool] = False
    email: str = Field(pattern=EMAIL_PATTERN)
    fullName: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8, max_length=20, repr=False)
    passwordRepeat: str = Field(min_length=8, max_length=20, repr=False)
    roles: list[Roles] = Field(default_factory=lambda: [Roles.USER])
    verified: Optional[bool] = None
    banned: Optional[bool] = None

    @field_validator("passwordRepeat")
    @classmethod
    def check_password_repeat(cls, value: str, info: ValidationInfo) -> str:
        if "password" in info.data and value != info.data["password"]:
            raise ValueError("passwordRepeat не совпадает с password")
        return value


class RegisterUserResponse(BaseModel):
    id: UUID
    email: str = Field(pattern=EMAIL_PATTERN)
    fullName: str = Field(min_length=1, max_length=100)
    verified: bool = Field(strict=True)
    # The current API includes banned in both registration and profile responses.
    banned: bool = Field(strict=True)
    roles: list[Roles]
    createdAt: datetime


class LoginResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    user: RegisterUserResponse
    accessToken: str = Field(min_length=1, repr=False)
    expiresIn: int
