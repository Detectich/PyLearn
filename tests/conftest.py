import os
from contextlib import ExitStack

import pytest
import requests

from api import ApiManager
from data import DataGenerator


@pytest.fixture(scope="session")
def base_url():
    return os.getenv("MOVIES_URL", "https://api.dev-cinescope.coconutqa.ru")


@pytest.fixture(scope="session")
def public(base_url):
    client = ApiManager(base_url)
    with client.session:
        yield client


@pytest.fixture(scope="session")
def admin(base_url):
    token = os.getenv("CINESCOPE_TOKEN")
    if not token:
        email = os.getenv("CINESCOPE_EMAIL")
        password = os.getenv("CINESCOPE_PASSWORD")
        if not email or not password:
            pytest.fail("Set CINESCOPE_TOKEN or CINESCOPE_EMAIL and CINESCOPE_PASSWORD")
        auth_url = os.getenv("AUTH_URL", "https://auth.dev-cinescope.coconutqa.ru")
        response = requests.post(
            auth_url.rstrip("/") + "/login",
            json={"email": email, "password": password},
            timeout=30,
        )
        response.raise_for_status()
        token = response.json()["accessToken"]
    client = ApiManager(base_url, token)
    with client.session:
        yield client.movies


@pytest.fixture(scope="session")
def genre_id(public):
    response = public.genres()
    assert response.status_code == 200
    genres = response.json()
    assert genres, "The test environment needs at least one genre"
    return genres[0]["id"]


@pytest.fixture
def payload(genre_id):
    return DataGenerator.movie(genre_id)


@pytest.fixture
def create_movie(admin):
    def cleanup(movie_id):
        response = admin.delete(movie_id)
        assert response.status_code in (200, 404), (movie_id, response.status_code)

    with ExitStack() as stack:
        def create(data):
            response = admin.create(data)
            assert response.status_code == 201, response.text
            movie = response.json()
            stack.callback(cleanup, movie["id"])
            return movie

        yield create


@pytest.fixture
def movie(create_movie, payload):
    return create_movie(payload)
