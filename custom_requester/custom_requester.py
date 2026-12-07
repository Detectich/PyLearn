class CustomRequester:
    def __init__(self, session, base_url):
        self.session = session
        self.base_url = base_url.rstrip("/")

    def send_request(self, method, endpoint, data=None, expected_status=200, **kwargs):
        response = self.session.request(
            method, self.base_url + endpoint, json=data, timeout=(10, 30), **kwargs
        )
        if expected_status is not None and response.status_code != expected_status:
            raise AssertionError(
                f"{method} {endpoint}: expected {expected_status}, got {response.status_code}"
            )
        return response

    def _update_session_headers(self, headers):
        self.session.headers.update(headers)
