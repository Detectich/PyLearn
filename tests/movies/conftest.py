import os
from contextlib import ExitStack

import pytest
import requests

from clients.api_manager import ApiManager
from utils.data_generator import DataGenerator


@pytest.fixture(scope="session")
def public():
    with requests.Session() as session:
        yield ApiManager(session)


@pytest.fixture(scope="session")
def admin():
    with requests.Session() as session:
        manager = ApiManager(session)
        token = os.getenv("CINESCOPE_TOKEN")
        if token:
            session.headers["Authorization"] = f"Bearer {token}"
        else:
            manager.auth_api.authenticate(
                (os.environ["CINESCOPE_EMAIL"], os.environ["CINESCOPE_PASSWORD"])
            )
        yield manager.movies_api


@pytest.fixture(scope="session")
def genre_id(public):
    response = public.movies_api.genres()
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
        response = admin.delete(movie_id, expected_status=None)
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
