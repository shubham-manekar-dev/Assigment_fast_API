from datetime import datetime, timezone

from sqlalchemy import Column, String
from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: int | None = Field(
        default=None,
        primary_key=True,
    )

    name: str = Field(
        max_length=100,
        nullable=False,
    )

    email: str = Field(
        sa_column=Column(
            String(320),
            unique=True,
            index=True,
            nullable=False,
        )
    )

    created_at: datetime = Field(
        default_factory=utc_now,
        nullable=False,
    )