from config.base_urls import AUTH_BASE_URL
from custom_requester.custom_requester import CustomRequester


class AuthApi(CustomRequester):
    def __init__(self, session):
        super().__init__(session, AUTH_BASE_URL)

    def register_user(self, user_data, expected_status=201):
        return self.send_request("POST", "/register", user_data, expected_status)

    def login_user(self, login_data, expected_status=200):
        return self.send_request("POST", "/login", login_data, expected_status)

    def authenticate(self, user_creds):
        email, password = user_creds
        login = self.login_user({"email": email, "password": password}).json()
        self._update_session_headers({"Authorization": f"Bearer {login['accessToken']}"})
        return login
