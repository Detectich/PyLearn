import pytest


def assert_fields(movie, expected):
    assert {key: movie[key] for key in expected} == expected


def test_create_movie(movie, payload):
    assert isinstance(movie["id"], int) and movie["id"] > 0
    assert_fields(movie, payload)


def test_list_movies(public):
    response = public.movies_api.list(page=1, pageSize=2)
    assert response.status_code == 200
    page = response.json()
    assert page["page"] == 1 and page["pageSize"] == 2
    assert len(page["movies"]) == min(2, page["count"])
    assert page["pageCount"] == (page["count"] + 1) // 2


def test_filter_by_price_and_location(public, create_movie, payload):
    included = create_movie(payload)
    other = {**payload, "name": payload["name"] + " SPB", "location": "SPB"}
    excluded = create_movie(other)
    response = public.movies_api.list(
        minPrice=payload["price"], maxPrice=payload["price"] + 1,
        locations="MSK", genreId=payload["genreId"], createdAt="desc", pageSize=20,
    )
    assert response.status_code == 200
    movies = response.json()["movies"]
    ids = {item["id"] for item in movies}
    assert included["id"] in ids and excluded["id"] not in ids
    for item in movies:
        assert payload["price"] <= item["price"] <= payload["price"] + 1
        assert_fields(item, {k: payload[k] for k in ("location", "genreId")})


def test_get_movie(public, movie, payload):
    response = public.movies_api.get(movie["id"])
    assert response.status_code == 200
    detail = response.json()
    assert_fields(detail, {**payload, "id": movie["id"]})
    assert detail["reviews"] == []


def test_update_movie(admin, public, movie):
    changes = {"name": movie["name"] + " edited", "price": movie["price"] + 1}
    response = admin.update(movie["id"], changes)
    assert response.status_code == 200
    assert_fields(response.json(), {**changes, "id": movie["id"]})
    saved = public.movies_api.get(movie["id"])
    assert saved.status_code == 200
    assert_fields(saved.json(), changes)


def test_delete_movie(admin, public, movie):
    response = admin.delete(movie["id"])
    assert response.status_code == 200
    assert response.json()["id"] == movie["id"]
    assert public.movies_api.get(movie["id"], expected_status=404).status_code == 404


@pytest.mark.parametrize("filters", [{"page": 0}, {"pageSize": 21}])
def test_invalid_pagination(public, filters):
    assert public.movies_api.list(expected_status=400, **filters).status_code == 400


def test_create_requires_name(admin, payload):
    del payload["name"]
    assert admin.create(payload, expected_status=400).status_code == 400


def test_duplicate_name(admin, movie, payload):
    assert admin.create(payload, expected_status=409).status_code == 409


def test_update_invalid_location(admin, public, movie):
    response = admin.update(movie["id"], {"location": "INVALID"}, expected_status=400)
    assert response.status_code == 400
    saved = public.movies_api.get(movie["id"])
    assert saved.status_code == 200
    assert saved.json()["location"] == movie["location"]


@pytest.mark.parametrize("operation", ["get", "update", "delete"])
def test_missing_movie(admin, public, movie, operation):
    movie_id = movie["id"]
    assert admin.delete(movie_id).status_code == 200
    if operation == "update":
        response = admin.update(movie_id, {"price": 150}, expected_status=404)
    elif operation == "delete":
        response = admin.delete(movie_id, expected_status=404)
    else:
        response = public.movies_api.get(movie_id, expected_status=404)
    assert response.status_code == 404
