from datetime import datetime, timezone
from uuid import uuid4
import allure
import pytest
from sqlalchemy import delete
from db_models.account import AccountTransactionTemplate
from db_models.user import UserDBModel
from db_requester.db_client import get_db_session, get_engine
from db_requester.db_helpers import DBHelper
from utils.data_generator import DataGenerator


@pytest.fixture(scope="session", autouse=True)
def close_database_engine():
    yield
    if get_engine.cache_info().currsize:
        get_engine().dispose()
        get_engine.cache_clear()


@pytest.fixture
def db_session():
    with get_db_session() as session:
        try:
            yield session
        finally:
            session.rollback()


@pytest.fixture
def db_helper(db_session):
    return DBHelper(db_session)


@pytest.fixture
def created_test_user(db_helper):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    user = db_helper.create_test_user(
        {
            "id": str(uuid4()),
            "email": DataGenerator.generate_random_email(),
            "full_name": DataGenerator.generate_random_name(),
            # No API login uses this isolated row. Never insert an actual account's password.
            "password": "not-an-authentication-credential",
            "created_at": now,
            "updated_at": now,
            "verified": False,
            "banned": False,
            "roles": ["USER"],
        }
    )
    yield user
    existing = db_helper.get_user_by_id(user.id)
    if existing is not None:
        db_helper.delete_user(existing)


@pytest.fixture
def accounts(db_session):
    key = uuid4().hex
    names = (f"module5-Stan-{key}", f"module5-Bob-{key}")
    with allure.step("Подготовить собственные учебные счета с балансами 1000 и 500"):
        db_session.add_all(
            [
                AccountTransactionTemplate(user=names[0], balance=1000),
                AccountTransactionTemplate(user=names[1], balance=500),
            ]
        )
        db_session.commit()
    try:
        yield names
    finally:
        with allure.step("Удалить только счета, созданные этим тестом"):
            db_session.rollback()
            db_session.execute(
                delete(AccountTransactionTemplate).where(
                    AccountTransactionTemplate.user.in_(names)
                )
            )
            db_session.commit()
