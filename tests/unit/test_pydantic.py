from copy import deepcopy
from uuid import uuid4
import allure
import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from constants.roles import Roles
from data.user_data import registration_data
from models.base_models import RegisterUserResponse, TestUser as UserRequest
from models.movie_models import MoviesPage as ContractPage
from sandbox import payloads
from sandbox.models import Movie, MovieDetails, MoviesPage

pytestmark = [pytest.mark.unit, pytest.mark.regression]


@allure.epic("Модуль 5")
@allure.feature("Pydantic")
class TestPydanticPractice:
    @pytest.mark.parametrize(
        "changes, location, kind",
        [
            ({"roles": "USER"}, ("roles",), "list_type"),
            ({"roles": ["SUPERUSER"]}, ("roles", 0), "enum"),
            ({"email": "не-почта"}, ("email",), "string_pattern_mismatch"),
            ({"passwordRepeat": "Different1"}, ("passwordRepeat",), "value_error"),
            ({"password": "short"}, ("password",), "string_too_short"),
            ({"fullName": ""}, ("fullName",), "string_too_short"),
        ],
        ids=[
            "scalar-role",
            "unknown-role",
            "invalid-email",
            "password-mismatch",
            "short-password",
            "empty-name",
        ],
    )
    def test_invalid_user_before_http(self, changes, location, kind, mocker):
        send = mocker.patch("requests.sessions.Session.request")
        data = registration_data().model_dump()
        data.update(changes)
        with pytest.raises(ValidationError) as error:
            UserRequest.model_validate(data)
        assert (location, kind) in [(e["loc"], e["type"]) for e in error.value.errors()]
        send.assert_not_called()

    def test_serialization_defaults_and_copy(self):
        user = registration_data()
        assert user.roles == [Roles.USER]
        assert user.verified is None and user.banned is None
        assert user.model_dump()["roles"] == [Roles.USER]
        assert user.model_dump(mode="json")["roles"] == ["USER"]
        assert "verified" in user.model_dump()
        assert "verified" not in user.model_dump(exclude_unset=True)
        assert "verified" not in user.model_dump(exclude_none=True)
        data = user.model_dump(exclude={"roles", "verified", "banned"})
        implicit_role = UserRequest.model_validate(data)
        assert "roles" not in implicit_role.model_dump(exclude_unset=True)
        assert UserRequest.model_validate_json(user.model_dump_json()) == user
        unchecked = user.model_copy(update={"email": "не-почта"})
        assert unchecked.email == "не-почта"
        with pytest.raises(ValidationError):
            UserRequest.model_validate(unchecked.model_dump())
        assert "password" not in repr(user)

    @pytest.mark.parametrize(
        "model,data,expected",
        [
            (
                MoviesPage,
                payloads.BROKEN_TYPES,
                {("movies", 1, "price"), ("movies", 1, "rating")},
            ),
            (MoviesPage, payloads.MISSING_NESTED, {("movies", 0, "genre")}),
            (
                MovieDetails,
                payloads.BROKEN_DEEP,
                {("reviews", 0, "rating"), ("reviews", 0, "user", "fullName")},
            ),
            (
                MovieDetails,
                payloads.MISSING_AUTHOR,
                {("reviews", 0, "user", "fullName")},
            ),
            (
                ContractPage,
                payloads.WITH_EXTRA_FIELDS,
                {
                    ("totalRevenue",),
                    ("movies", 0, "ageRating"),
                    ("movies", 0, "isPromoted"),
                },
            ),
        ],
        ids=["types", "missing-genre", "deep-types", "missing-author", "nested-extras"],
    )
    def test_nested_error_locations(self, model, data, expected):
        with pytest.raises(ValidationError) as error:
            model.model_validate(data)
        assert {e["loc"] for e in error.value.errors()} == expected

    def test_nested_objects_and_roundtrip(self):
        page = MoviesPage.model_validate(payloads.MOVIES_PAGE)
        assert page.movies[0].genre.name == "Анимация"
        assert page.movies[1].genre.name == "Криминал"
        assert page.movies[0].genre.id is None
        details = MovieDetails.model_validate(payloads.MOVIE_DETAILS)
        assert details.reviews[0].user.fullName == "Melissa Ellis"
        assert MoviesPage.model_validate_json(page.model_dump_json()) == page

    def test_id_strict_only_and_full_strict_python_vs_json(self):
        data = deepcopy(payloads.MOVIES_PAGE["movies"][0])
        data["id"] = "110"
        with pytest.raises(ValidationError) as error:
            Movie.model_validate(data)
        assert [e["loc"] for e in error.value.errors()] == [("id",)]

        class StrictMovie(Movie):
            model_config = ConfigDict(strict=True)

        class StrictPage(MoviesPage):
            movies: list[StrictMovie]

        with pytest.raises(ValidationError) as error:
            StrictPage.model_validate(payloads.MOVIES_PAGE)
        assert {e["loc"] for e in error.value.errors()} == {
            ("movies", i, key) for i in (0, 1) for key in ("location", "createdAt")
        }
        assert StrictPage.model_validate_json(
            MoviesPage.model_validate(payloads.MOVIES_PAGE).model_dump_json()
        )
        bad_price = deepcopy(payloads.MOVIES_PAGE)
        bad_price["movies"][1]["price"] = "130"
        with pytest.raises(ValidationError) as error:
            StrictPage.model_validate(bad_price)
        assert {e["loc"] for e in error.value.errors()} == {
            ("movies", i, key) for i in (0, 1) for key in ("location", "createdAt")
        } | {("movies", 1, "price")}

    def test_missing_banned_is_a_real_missing_field_error(self):
        # Unlike the old lesson text, current live registration DOES include banned.
        sample = {
            "id": str(uuid4()),
            "email": "qa@example.com",
            "fullName": "QA",
            "verified": True,
            "roles": ["USER"],
            "createdAt": "2026-01-01T00:00:00Z",
        }
        with pytest.raises(ValidationError) as error:
            RegisterUserResponse.model_validate(sample)
        assert error.value.errors()[0]["loc"] == ("banned",)
        assert error.value.errors()[0]["type"] == "missing"

    def test_validator_field_order_experiment(self):
        observed = []

        class ReversedPasswords(BaseModel):
            passwordRepeat: str
            password: str

            @field_validator("passwordRepeat")
            @classmethod
            def check_repeat(cls, value, info):
                observed.append(set(info.data))
                if "password" in info.data and value != info.data["password"]:
                    raise ValueError("different passwords")
                return value

        result = ReversedPasswords(passwordRepeat="different", password="password")
        assert observed == [set()]
        assert result.passwordRepeat != result.password
        # Actual request model keeps password BEFORE passwordRepeat and rejects mismatch.
        with pytest.raises(ValidationError):
            UserRequest(
                email="qa@example.com",
                fullName="QA",
                password="Password1",
                passwordRepeat="Password2",
            )
