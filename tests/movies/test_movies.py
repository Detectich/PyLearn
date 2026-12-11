import pytest

from constants.roles import Roles


def assert_fields(movie, expected):
    assert {key: movie[key] for key in expected} == expected


def test_create_movie(movie, payload):
    assert isinstance(movie["id"], int) and movie["id"] > 0
    assert_fields(movie, payload)


def test_list_movies(public):
    response = public.movies_api.list(page=1, pageSize=2)
    page = response.json()
    assert page["page"] == 1 and page["pageSize"] == 2
    assert len(page["movies"]) == min(2, page["count"])
    assert page["pageCount"] == (page["count"] + page["pageSize"] - 1) // page["pageSize"]


def test_filter_by_price_and_location(public, create_movie, payload):
    included = create_movie(payload)
    other = {**payload, "name": payload["name"] + " SPB", "location": "SPB"}
    excluded = create_movie(other)
    response = public.movies_api.list(
        minPrice=payload["price"], maxPrice=payload["price"] + 1,
        locations="MSK", genreId=payload["genreId"], createdAt="desc", pageSize=20,
    )
    movies = response.json()["movies"]
    ids = {item["id"] for item in movies}
    assert included["id"] in ids and excluded["id"] not in ids
    for item in movies:
        assert payload["price"] <= item["price"] <= payload["price"] + 1
        assert_fields(item, {k: payload[k] for k in ("location", "genreId")})


def test_get_movie(public, movie, payload):
    response = public.movies_api.get(movie["id"])
    detail = response.json()
    assert_fields(detail, {**payload, "id": movie["id"]})
    assert detail["reviews"] == []


def test_update_movie(super_admin, public, movie):
    changes = {"name": movie["name"] + " edited", "price": movie["price"] + 1}
    response = super_admin.api.movies_api.update(movie["id"], changes)
    assert_fields(response.json(), {**changes, "id": movie["id"]})
    saved = public.movies_api.get(movie["id"])
    assert_fields(saved.json(), changes)


@pytest.mark.parametrize(
    "role_user, expected_status",
    [
        pytest.param(Roles.USER, 403, id="user-forbidden"),
        pytest.param(Roles.ADMIN, 403, id="admin-forbidden"),
        pytest.param(Roles.SUPER_ADMIN, 200, id="super-admin-allowed"),
    ],
    indirect=["role_user"],
)
def test_delete_movie(role_user, expected_status, public, movie, payload):
    response = role_user.api.movies_api.delete(movie["id"], expected_status=expected_status)
    if expected_status == 200:
        assert response.json()["id"] == movie["id"]
        public.movies_api.get(movie["id"], expected_status=404)
    else:
        saved = public.movies_api.get(movie["id"]).json()
        assert_fields(saved, {**payload, "id": movie["id"]})


def test_user_cannot_create_movie(common_user, create_movie, payload):
    common_user.api.movies_api.create(payload, expected_status=403)
    # The same valid data succeeds as SUPER_ADMIN, and USER can read the film.
    movie = create_movie(payload)
    saved = common_user.api.movies_api.get(movie["id"]).json()
    assert_fields(saved, {**payload, "id": movie["id"]})


@pytest.mark.parametrize("filters", [{"page": 0}, {"pageSize": 21}])
def test_invalid_pagination(public, filters):
    public.movies_api.list(expected_status=400, **filters)


def test_create_requires_name(super_admin, payload):
    del payload["name"]
    super_admin.api.movies_api.create(payload, expected_status=400)


def test_duplicate_name(super_admin, movie, payload):
    super_admin.api.movies_api.create(payload, expected_status=409)


def test_update_invalid_location(super_admin, public, movie):
    super_admin.api.movies_api.update(movie["id"], {"location": "INVALID"}, expected_status=400)
    saved = public.movies_api.get(movie["id"])
    assert saved.json()["location"] == movie["location"]


@pytest.mark.parametrize("operation", ["get", "update", "delete"])
def test_missing_movie(super_admin, public, movie, operation):
    movie_id = movie["id"]
    super_admin.api.movies_api.delete(movie_id, expected_status=200)
    if operation == "update":
        super_admin.api.movies_api.update(movie_id, {"price": 150}, expected_status=404)
    elif operation == "delete":
        super_admin.api.movies_api.delete(movie_id, expected_status=404)
    elif operation == "get":
        public.movies_api.get(movie_id, expected_status=404)
    else:
        pytest.fail(f"Unknown movie operation: {operation}")


@pytest.mark.parametrize(
    "filter_name, field, matching_value, excluded_value",
    [
        pytest.param("minPrice", "price", 500, 499, id="min-price-inclusive"),
        pytest.param("maxPrice", "price", 500, 501, id="max-price-inclusive"),
        pytest.param("locations", "location", "MSK", "SPB", id="moscow"),
        pytest.param("locations", "location", "SPB", "MSK", id="saint-petersburg"),
        pytest.param("published", "published", True, False, id="published"),
        pytest.param("published", "published", False, True, id="unpublished"),
    ],
)
def test_filter_movies(
    public, create_movie, payload, filter_name, field, matching_value, excluded_value,
):
    matching = {**payload, field: matching_value}
    excluded = {**matching, "name": payload["name"] + " excluded", field: excluded_value}
    included_movie = create_movie(matching)
    excluded_movie = create_movie(excluded)
    filters = {
        "minPrice": 1, "maxPrice": 1000, "genreId": matching["genreId"],
        "locations": matching["location"], "published": str(matching["published"]).lower(),
        "createdAt": "desc", "pageSize": 20,
    }
    filters[filter_name] = (
        str(matching_value).lower() if isinstance(matching_value, bool) else matching_value
    )
    movies = public.movies_api.list(**filters).json()["movies"]
    ids = {item["id"] for item in movies}
    assert included_movie["id"] in ids
    assert excluded_movie["id"] not in ids
    for item in movies:
        if filter_name == "minPrice":
            assert item[field] >= matching_value
        elif filter_name == "maxPrice":
            assert item[field] <= matching_value
        else:
            assert item[field] == matching_value


@pytest.mark.parametrize("genre_index", [0, 1], ids=["first-genre", "second-genre"])
def test_filter_movies_by_genre(public, create_movie, payload, available_genres, genre_index):
    assert len(available_genres) >= 2, "The genre filter test needs two existing genres"
    genre_id = available_genres[genre_index]["id"]
    other_genre_id = available_genres[1 - genre_index]["id"]
    matching = {**payload, "genreId": genre_id}
    included_movie = create_movie(matching)
    excluded_movie = create_movie({
        **matching, "name": payload["name"] + " other genre", "genreId": other_genre_id,
    })
    movies = public.movies_api.list(
        genreId=genre_id, minPrice=payload["price"], maxPrice=payload["price"] + 1,
        locations=payload["location"], published="true", createdAt="desc", pageSize=20,
    ).json()["movies"]
    ids = {item["id"] for item in movies}
    assert included_movie["id"] in ids
    assert excluded_movie["id"] not in ids
    assert all(item["genreId"] == genre_id for item in movies)
