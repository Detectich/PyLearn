from datetime import datetime
from sqlalchemy import Boolean, DateTime, Text
from sqlalchemy.dialects.postgresql import ARRAY, ENUM
from sqlalchemy.orm import Mapped, mapped_column
from db_models.base import Base


class UserDBModel(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(Text, primary_key=True)
    email: Mapped[str] = mapped_column(Text)
    full_name: Mapped[str] = mapped_column(Text)
    password: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    updated_at: Mapped[datetime] = mapped_column(DateTime)
    verified: Mapped[bool] = mapped_column(Boolean)
    banned: Mapped[bool] = mapped_column(Boolean)
    roles: Mapped[list[str]] = mapped_column(
        ARRAY(ENUM("USER", "ADMIN", "SUPER_ADMIN", name="Role", create_type=False))
    )

    def __repr__(self):
        return f"UserDBModel(id={self.id!r}, email={self.email!r})"
