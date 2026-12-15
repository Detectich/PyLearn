from pydantic import BaseModel

from config.base_urls import AUTH_BASE_URL
from custom_requester.custom_requester import CustomRequester


class UserApi(CustomRequester):
    def __init__(self, session):
        super().__init__(session, AUTH_BASE_URL)

    def get_me(self, expected_status=200):
        return self.send_request("GET", "/user/me", expected_status=expected_status)

    def get_user_info(self, user_id, expected_status=200):
        return self.send_request(
            "GET", f"/user/{user_id}", expected_status=expected_status
        )

    def create_user(self, data, expected_status=201):
        if isinstance(data, BaseModel):
            # POST /user has a different DTO from POST /register.
            data = data.model_dump(
                mode="json",
                exclude_unset=True,
                exclude={"roles", "passwordRepeat"},
            )
        return self.send_request("POST", "/user", data, expected_status)

    def update_user(self, user_id, changes, expected_status=200):
        return self.send_request("PATCH", f"/user/{user_id}", changes, expected_status)

    def delete_user(self, user_id, expected_status=200):
        return self.send_request(
            "DELETE", f"/user/{user_id}", expected_status=expected_status
        )
