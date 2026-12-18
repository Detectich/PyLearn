from dataclasses import dataclass, field
from typing import Optional

from clients.api_manager import ApiManager
from constants.roles import Roles


@dataclass
class User:
    email: str
    password: str = field(repr=False)
    roles: list[Roles]
    api: ApiManager = field(repr=False)
    id: Optional[str] = None

    @property
    def creds(self) -> tuple[str, str]:
        return self.email, self.password
