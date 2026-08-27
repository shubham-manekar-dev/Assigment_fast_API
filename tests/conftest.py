from collections.abc import Generator
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.engine import Engine
from sqlalchemy.pool import StaticPool
from sqlmodel import (
    Session,
    SQLModel,
    create_engine,
)

from app.dependencies import get_session
from app.main import app
from app.models import User


@pytest.fixture()
def test_engine() -> Generator[
    Engine,
    None,
    None,
]:
    engine = create_engine(
        "sqlite://",
        connect_args={
            "check_same_thread": False,
        },
        poolclass=StaticPool,
    )

    SQLModel.metadata.create_all(
        engine
    )

    yield engine

    SQLModel.metadata.drop_all(
        engine
    )

    engine.dispose()


@pytest.fixture()
def session(
    test_engine: Engine,
) -> Generator[
    Session,
    None,
    None,
]:

    with Session(
        test_engine
    ) as session:
        yield session


@pytest.fixture()
def mock_query_logger() -> Generator[
    MagicMock,
    None,
    None,
]:

    with patch(
        "app.main.log_query"
    ) as mock_logger:
        yield mock_logger


@pytest.fixture()
def client(
    test_engine: Engine,
    mock_query_logger: MagicMock,
) -> Generator[
    TestClient,
    None,
    None,
]:

    def override_get_session():
        with Session(
            test_engine
        ) as session:
            yield session

    app.dependency_overrides[
        get_session
    ] = override_get_session

    test_client = TestClient(
        app
    )

    yield test_client

    test_client.close()

    app.dependency_overrides.pop(
        get_session,
        None,
    )


@pytest.fixture()
def sample_users(
    session: Session,
) -> list[User]:

    users = [
        User(
            name=f"User {number:02d}",
            email=(
                f"user{number:02d}"
                "@example.com"
            ),
        )
        for number in range(
            1,
            26,
        )
    ]

    session.add_all(
        users
    )

    session.commit()

    for user in users:
        session.refresh(
            user
        )

    return users