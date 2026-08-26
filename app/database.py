from sqlmodel import SQLModel, create_engine

from app.models import User  # Important: registers User metadata


DATABASE_URL = "sqlite:///./users.db"


engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False,
    },
    echo=True,
)


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)