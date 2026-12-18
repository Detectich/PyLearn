from unittest.mock import Mock

import pytest

from custom_requester.custom_requester import CustomRequester
from models.base_models import TestUser
from utils.reporting import redact

pytestmark = pytest.mark.unit


def test_model_serialization_preserves_dict_negative_requests(mocker):
    session = Mock()
    session.request.return_value.status_code = 200
    session.request.return_value.json.return_value = {}
    mocker.patch("custom_requester.custom_requester.attach_json")
    requester = CustomRequester(session, "https://example.test")
    user = TestUser(
        email="qa@example.com",
        fullName="QA",
        password="Synthetic1",
        passwordRepeat="Synthetic1",
    )
    requester.send_request("POST", "/register", user)
    body = session.request.call_args.kwargs["json"]
    assert "verified" not in body and "roles" not in body
    assert body["email"] == user.email
    negative = {"email": "invalid", "password": "short"}
    requester.send_request("POST", "/register", negative)
    assert session.request.call_args.kwargs["json"] == negative


def test_nested_redaction_does_not_modify_original():
    raw = {
        "password": "secret",
        "nested": [{"accessToken": "bearer", "Authorization": "auth", "id": 1}],
    }
    safe = redact(raw)
    assert safe == {
        "password": "<redacted>",
        "nested": [
            {"accessToken": "<redacted>", "Authorization": "<redacted>", "id": 1}
        ],
    }
    assert raw["password"] == "secret"
