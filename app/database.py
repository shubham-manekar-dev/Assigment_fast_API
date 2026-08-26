from sqlmodel import SQLModel, create_engine

from app.config import settings
from app.models import User

DATABASE_URL = "sqlite:///./users.db"

engine = create_engine(
    settings.database_url,
    connect_args={
        "check_same_thread": False,
    },
    echo=False,
)


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)