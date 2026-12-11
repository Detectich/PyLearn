from contextlib import ExitStack

import pytest

from utils.data_generator import DataGenerator


@pytest.fixture
def public(user_session):
    return user_session()


@pytest.fixture
def available_genres(public):
    genres = public.movies_api.genres().json()
    assert genres, "The test environment needs at least one genre"
    return genres


@pytest.fixture
def genre_id(available_genres):
    return available_genres[0]["id"]


@pytest.fixture
def payload(genre_id):
    return DataGenerator.movie(genre_id)


@pytest.fixture
def create_movie(super_admin):
    movies_api = super_admin.api.movies_api

    def cleanup(movie_id):
        response = movies_api.delete(movie_id, expected_status=None)
        assert response.status_code in (200, 404), (movie_id, response.status_code)

    with ExitStack() as stack:
        def create(data):
            movie = movies_api.create(data).json()
            stack.callback(cleanup, movie["id"])
            return movie

        yield create


@pytest.fixture
def movie(create_movie, payload):
    return create_movie(payload)
