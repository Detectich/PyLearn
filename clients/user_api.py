from config.base_urls import AUTH_BASE_URL
from custom_requester.custom_requester import CustomRequester


class UserApi(CustomRequester):
    def __init__(self, session):
        super().__init__(session, AUTH_BASE_URL)

    def get_me(self):
        return self.send_request("GET", "/user/me")

    def get_user_info(self, user_id, expected_status=200):
        return self.send_request("GET", f"/user/{user_id}", expected_status=expected_status)

    def delete_user(self, user_id, expected_status=200):
        return self.send_request("DELETE", f"/user/{user_id}", expected_status=expected_status)
