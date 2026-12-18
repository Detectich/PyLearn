import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import URL

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


class MoviesDbCreds:
    @staticmethod
    def url():
        required = (
            "DB_MOVIES_HOST",
            "DB_MOVIES_NAME",
            "DB_MOVIES_USERNAME",
            "DB_MOVIES_PASSWORD",
        )
        missing = [key for key in required if not os.getenv(key)]
        if missing:
            raise RuntimeError("Заполните .env: " + ", ".join(missing))
        return URL.create(
            "postgresql+psycopg2",
            username=os.environ["DB_MOVIES_USERNAME"],
            password=os.environ["DB_MOVIES_PASSWORD"],
            host=os.environ["DB_MOVIES_HOST"],
            port=int(os.getenv("DB_MOVIES_PORT", "31200")),
            database=os.environ["DB_MOVIES_NAME"],
        )
