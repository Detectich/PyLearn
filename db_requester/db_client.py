"""Ленивое подключение. Импорт модуля не обращается к БД и не меняет схему."""

from functools import lru_cache
import psycopg2
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from resources.db_creds import MoviesDbCreds


@lru_cache(maxsize=1)
def get_engine():
    return create_engine(
        MoviesDbCreds.url(),
        pool_pre_ping=True,
        echo=False,
        hide_parameters=True,
        connect_args={"connect_timeout": 10, "options": "-c statement_timeout=15000"},
    )


def get_db_session():
    return sessionmaker(bind=get_engine(), expire_on_commit=False)()


def postgres_version():
    with get_engine().connect() as connection:
        return connection.execute(text("SELECT version()")).scalar_one()


def psycopg_version():
    url = MoviesDbCreds.url()
    connection = psycopg2.connect(
        dbname=url.database,
        user=url.username,
        password=url.password,
        host=url.host,
        port=url.port,
        connect_timeout=10,
    )
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT version()")
            return cursor.fetchone()[0]
    finally:
        connection.close()


if __name__ == "__main__":
    try:
        print(postgres_version())
        print(psycopg_version())
    finally:
        get_engine().dispose()
