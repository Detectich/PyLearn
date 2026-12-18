"""Запуск: python -m sandbox.playground. Негативные опыты ожидаемо перехватываются."""

from copy import deepcopy
import json
from typing import Optional

from pydantic import ConfigDict, ValidationError
from models.base_models import TestUser as UserRequest
from sandbox import payloads
from sandbox.models import Genre, Movie, MovieDetails, MoviesPage
from utils.reporting import redact


def errors(model, data, **kwargs):
    try:
        model.model_validate(data, **kwargs)
    except ValidationError as exc:
        result = [(item["loc"], item["type"]) for item in exc.errors()]
        print(result)
        return result
    raise AssertionError("Expected ValidationError")


def main():
    user = UserRequest(
        email="qa@example.com",
        fullName="Sandbox User",
        password="Sandbox1",
        passwordRepeat="Sandbox1",
    )
    print("TestUser:", user)  # repr=False hides both synthetic passwords.
    for label, options in [
        ("model_dump_json()", {}),
        ("model_dump_json(exclude_unset=True)", {"exclude_unset": True}),
        ("model_dump_json(exclude_none=True)", {"exclude_none": True}),
    ]:
        print(
            label,
            json.dumps(
                redact(json.loads(user.model_dump_json(**options))), ensure_ascii=False
            ),
        )
    for roles in ("USER", ["SUPERUSER"]):
        data = user.model_dump()
        data["roles"] = roles
        try:
            UserRequest.model_validate(data)
        except ValidationError as error:
            for item in error.errors():
                print(
                    "roles error:",
                    item["loc"],
                    "input_value=",
                    item["input"],
                    item["msg"],
                )
        else:
            raise AssertionError("Invalid roles must fail validation")
    page = MoviesPage.model_validate(payloads.MOVIES_PAGE)
    print(
        type(page.movies).__name__,
        type(page.movies[0]).__name__,
        type(page.movies[0].genre).__name__,
    )
    print(page.movies[0].genre.name, page.movies[1].genre.name, page.movies[0].genre.id)
    details = MovieDetails.model_validate(payloads.MOVIE_DETAILS)
    print(
        details.reviews[0].user.fullName,
        type(details.createdAt).__name__,
        details.location,
    )
    errors(MoviesPage, payloads.BROKEN_TYPES)
    errors(MovieDetails, payloads.BROKEN_DEEP)
    errors(MoviesPage, payloads.MISSING_NESTED)
    errors(MovieDetails, payloads.MISSING_AUTHOR)

    class OptionalGenreMovie(Movie):
        genre: Optional[Genre] = None

    missing_movie = payloads.MISSING_NESTED["movies"][0]
    print("Optional genre:", OptionalGenreMovie.model_validate(missing_movie).genre)
    print(
        "Production/base genre remains required:",
        Movie.model_fields["genre"].is_required(),
    )

    class AllowPage(MoviesPage):
        model_config = ConfigDict(extra="allow")

    class ForbidPage(MoviesPage):
        model_config = ConfigDict(extra="forbid")

    ignored = MoviesPage.model_validate(payloads.WITH_EXTRA_FIELDS)
    print("ignore has totalRevenue:", hasattr(ignored, "totalRevenue"))
    print(
        "allow extras:",
        AllowPage.model_validate(payloads.WITH_EXTRA_FIELDS).model_extra,
    )
    errors(ForbidPage, payloads.WITH_EXTRA_FIELDS)
    # Production models share extra='forbid' at EVERY nesting level.
    from models.movie_models import MoviesPage as ContractPage

    errors(ContractPage, payloads.WITH_EXTRA_FIELDS)

    sample = deepcopy(payloads.MOVIES_PAGE["movies"][0])
    sample["price"] = "130"
    print("lax price:", Movie.model_validate(sample).price)

    class StrictMovie(Movie):
        model_config = ConfigDict(strict=True)

    errors(StrictMovie, sample)
    sample["price"] = 130
    sample["id"] = "110"
    errors(Movie, sample)

    class StrictPage(MoviesPage):
        movies: list[StrictMovie]

    errors(StrictPage, payloads.MOVIES_PAGE)
    strict_json = StrictPage.model_validate_json(page.model_dump_json())
    print("strict JSON date:", type(strict_json.movies[0].createdAt).__name__)
    assert MoviesPage.model_validate_json(page.model_dump_json()) == page


if __name__ == "__main__":
    main()
