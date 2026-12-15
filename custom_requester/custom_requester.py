import allure
from pydantic import BaseModel

from utils.reporting import attach_json


class CustomRequester:
    def __init__(self, session, base_url):
        self.session = session
        self.base_url = base_url.rstrip("/")

    def send_request(self, method, endpoint, data=None, expected_status=200, **kwargs):
        if isinstance(data, BaseModel):
            data = data.model_dump(mode="json", exclude_unset=True)
        # Never put headers, credentials, query strings or a full URL in a step title.
        operation = endpoint.split("/")[1] if "/" in endpoint else endpoint
        with allure.step(f"HTTP {method} /{operation}"):
            if data is not None:
                attach_json(data, "Request body (redacted)")
            response = self.session.request(
                method, self.base_url + endpoint, json=data, timeout=(10, 30), **kwargs
            )
            try:
                attach_json(
                    response.json(), f"Response {response.status_code} (redacted)"
                )
            except ValueError:
                # Non-JSON bodies can contain upstream credentials or personal data.
                pass
            if expected_status is not None and response.status_code != expected_status:
                raise AssertionError(
                    f"{method} /{operation}: expected {expected_status}, got {response.status_code}"
                )
            return response

    def _update_session_headers(self, headers):
        self.session.headers.update(headers)
