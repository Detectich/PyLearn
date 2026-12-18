"""HTTP attachments omit credentials, tokens and identifying request parameters."""

import json
from collections.abc import Mapping

import allure
from pydantic import BaseModel

SENSITIVE_FIELDS = {
    "password",
    "passwordrepeat",
    "accesstoken",
    "refreshtoken",
    "authorization",
    "token",
}


def redact(value):
    if isinstance(value, BaseModel):
        value = value.model_dump(mode="json", exclude_unset=True)
    if isinstance(value, Mapping):
        return {
            key: "<redacted>" if str(key).lower() in SENSITIVE_FIELDS else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [redact(item) for item in value]
    return value


def attach_json(value, name):
    allure.attach(
        json.dumps(redact(value), ensure_ascii=False, default=str, indent=2),
        name=name,
        attachment_type=allure.attachment_type.JSON,
    )
