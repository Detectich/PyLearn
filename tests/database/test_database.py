from datetime import datetime, timezone
import allure
import pytest
from pytest_check import check
from sqlalchemy import select, text

from db_models.account import AccountTransactionTemplate as Account
from db_models.movies import MovieDBModel
from db_requester.db_client import get_db_session, postgres_version, psycopg_version
from db_requester.transactions import transfer_money
from models.movie_models import Movie
from utils.data_generator import DataGenerator

pytestmark = [pytest.mark.db, pytest.mark.integration, pytest.mark.regression]


@allure.epic("Cinescope")
@allure.feature("PostgreSQL")
@allure.label("owner", "Detectich")
class TestDatabasePractice:
    @allure.title("Версия PostgreSQL через SQLAlchemy и psycopg2")
    @pytest.mark.healthcheck
    @pytest.mark.slow
    def test_database_connection(self):
        assert postgres_version() == psycopg_version()

    @allure.title(
        "Поиск собственного тестового пользователя через ORM и параметризованный SQL"
    )
    def test_created_user_queries(self, db_helper, db_session, created_test_user):
        user = created_test_user
        assert db_helper.get_user_by_id(user.id).email == user.email
        assert db_helper.get_user_by_email(user.email).id == user.id
        assert db_helper.user_exists_by_email(user.email)
        row = db_session.execute(
            text("SELECT id, email FROM users WHERE id=:id"), {"id": user.id}
        ).one()
        assert row.email == user.email
        assert not db_helper.user_exists_by_email("' OR 1=1 --")

    @allure.title(
        "Фильм отсутствует в БД, появляется после POST и исчезает после DELETE"
    )
    @pytest.mark.api
    @pytest.mark.movies
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.slow
    def test_movie_lifecycle_in_database(self, db_helper, super_admin):
        genres = super_admin.api.movies_api.genres().json()
        payload = DataGenerator.movie(genres[0]["id"])
        with allure.step("Убедиться в отсутствии фильма до запроса"):
            assert db_helper.get_movie_by_name(payload["name"]) is None
        raw = super_admin.api.movies_api.create(payload).json()
        try:
            movie = Movie.model_validate(raw)
            with allure.step("Сравнить сохранённые в БД поля с API"):
                saved = db_helper.get_movie_by_id(movie.id)
                assert (
                    saved is not None
                ), "API и PostgreSQL должны относиться к одному стенду"
                check.equal(saved.id, movie.id)
                check.equal(saved.name, movie.name)
                check.equal(saved.price, movie.price)
                check.equal(saved.genre_id, movie.genreId)
                check.equal(saved.image_url, movie.imageUrl)
                check.equal(saved.location, movie.location.value)
                check.equal(saved.description, movie.description)
                check.equal(saved.published, movie.published)
                check.equal(saved.rating, movie.rating)
                check.equal(
                    saved.created_at,
                    movie.createdAt.astimezone(timezone.utc).replace(tzinfo=None),
                )
            with allure.step("Удалить через API и проверить отсутствие в БД"):
                super_admin.api.movies_api.delete(movie.id)
                assert db_helper.get_movie_by_id(movie.id) is None
        finally:
            response = super_admin.api.movies_api.delete(
                raw["id"], expected_status=None
            )
            assert response.status_code in (200, 404)

    @allure.title("Удаление стабильно: предварительная запись фильма через ORM")
    @pytest.mark.api
    @pytest.mark.movies
    @pytest.mark.slow
    def test_delete_movie_prepared_in_database(
        self, db_session, db_helper, super_admin
    ):
        genre = super_admin.api.movies_api.genres().json()[0]["id"]
        payload = DataGenerator.movie(genre)
        assert db_helper.get_movie_by_name(payload["name"]) is None
        movie = MovieDBModel(
            name=payload["name"],
            price=payload["price"],
            description=payload["description"],
            image_url=payload["imageUrl"],
            location=payload["location"],
            published=True,
            rating=0,
            genre_id=genre,
            created_at=datetime.now(timezone.utc).replace(tzinfo=None),
        )
        db_session.add(movie)
        db_session.commit()
        movie_id = movie.id
        try:
            assert db_helper.get_movie_by_id(movie_id) is not None
            super_admin.api.movies_api.delete(movie_id)
            assert db_helper.get_movie_by_id(movie_id) is None
        finally:
            db_session.rollback()
            existing = db_helper.get_movie_by_id(movie_id)
            if existing is not None:
                db_session.delete(existing)
                db_session.commit()

    @allure.story("Атомарные транзакции")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Учебный перевод: {scenario}")
    @allure.description(
        "Проверка commit, отказа при недостатке средств и rollback после списания; итог читается новой сессией, собственные счета очищаются в teardown."
    )
    @pytest.mark.parametrize(
        "scenario,amount,expected",
        [
            pytest.param("success", 200, (800, 700), marks=pytest.mark.slow),
            ("insufficient-funds", 1001, (1000, 500)),
            pytest.param(
                "failure-after-debit", 200, (1000, 500), marks=pytest.mark.slow
            ),
        ],
        ids=["commit", "insufficient-funds-rollback", "mid-transfer-rollback"],
    )
    def test_accounts_transaction_template(
        self, db_session, accounts, scenario, amount, expected
    ):
        sender, recipient = accounts

        def fail_after_debit():
            raise RuntimeError("Искусственная ошибка после списания")

        with allure.step("Проверить стартовые балансы"):
            assert db_session.get(Account, sender).balance == 1000
            assert db_session.get(Account, recipient).balance == 500
        if scenario == "success":
            transfer_money(db_session, sender, recipient, amount)
        else:
            exception = ValueError if scenario == "insufficient-funds" else RuntimeError
            with pytest.raises(exception):
                transfer_money(
                    db_session,
                    sender,
                    recipient,
                    amount,
                    after_debit=(
                        fail_after_debit if scenario == "failure-after-debit" else None
                    ),
                )
        with allure.step("Проверить итог в НОВОЙ сессии, а не в identity map"):
            with get_db_session() as observer:
                actual = (
                    observer.get(Account, sender).balance,
                    observer.get(Account, recipient).balance,
                )
                assert actual == expected
                assert sum(actual) == 1500
