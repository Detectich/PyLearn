import requests


class CustomRequester:
    def __init__(self, base_url, session):
        self.base_url = base_url.rstrip("/")
        self.session = session

    def request(self, method, path, **kwargs):
        return self.session.request(
            method, self.base_url + path, timeout=(10, 30), **kwargs
        )


class MoviesApi(CustomRequester):
    def list(self, **filters):
        return self.request("GET", "/movies", params=filters)

    def get(self, movie_id):
        return self.request("GET", f"/movies/{movie_id}")

    def create(self, data):
        return self.request("POST", "/movies", json=data)

    def update(self, movie_id, changes):
        return self.request("PATCH", f"/movies/{movie_id}", json=changes)

    def delete(self, movie_id):
        return self.request("DELETE", f"/movies/{movie_id}")


class ApiManager:
    def __init__(self, base_url, token=None):
        self.session = requests.Session()
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"
        self.movies = MoviesApi(base_url, self.session)

    def genres(self):
        return self.movies.request("GET", "/genres")
