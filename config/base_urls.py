import os
from pathlib import Path

from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parents[1] / ".env")

AUTH_BASE_URL = os.getenv("AUTH_URL", "https://auth.dev-cinescope.coconutqa.ru")
MOVIES_BASE_URL = os.getenv("MOVIES_URL", "https://api.dev-cinescope.coconutqa.ru")
