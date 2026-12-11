from config.base_urls import MOVIES_BASE_URL
from custom_requester.custom_requester import CustomRequester


class MoviesApi(CustomRequester):
    def __init__(self, session):
        super().__init__(session, MOVIES_BASE_URL)

    def list(self, expected_status=200, **filters):
        return self.send_request("GET", "/movies", params=filters, expected_status=expected_status)

    def get(self, movie_id, expected_status=200):
        return self.send_request("GET", f"/movies/{movie_id}", expected_status=expected_status)

    def create(self, data, expected_status=201):
        return self.send_request("POST", "/movies", data, expected_status)

    def update(self, movie_id, changes, expected_status=200):
        return self.send_request("PATCH", f"/movies/{movie_id}", changes, expected_status)

    def delete(self, movie_id, expected_status=200):
        return self.send_request("DELETE", f"/movies/{movie_id}", expected_status=expected_status)

    def genres(self, expected_status=200):
        return self.send_request("GET", "/genres", expected_status=expected_status)
