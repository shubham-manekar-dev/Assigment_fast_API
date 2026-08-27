from datetime import datetime
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from app.config import settings
from app.models import User


def test_create_user_success(
    client: TestClient,
) -> None:

    response = client.post(
        "/api/v1/users",
        json={
            "name": "John Smith",
            "email": "john@example.com",
        },
    )

    assert (
        response.status_code
        == 201
    )

    body = response.json()

    assert (
        body["name"]
        == "John Smith"
    )

    assert (
        body["email"]
        == "john@example.com"
    )


def test_create_user_returns_id(
    client: TestClient,
) -> None:

    response = client.post(
        "/api/v1/users",
        json={
            "name": "John Smith",
            "email": "john@example.com",
        },
    )

    body = response.json()

    assert (
        response.status_code
        == 201
    )

    assert isinstance(
        body["id"],
        int,
    )

    assert (
        body["id"]
        > 0
    )


def test_created_at_generated(
    client: TestClient,
) -> None:

    response = client.post(
        "/api/v1/users",
        json={
            "name": "John Smith",
            "email": "john@example.com",
        },
    )

    assert (
        response.status_code
        == 201
    )

    created_at_text = (
        response.json()[
            "created_at"
        ]
    )

    created_at = (
        datetime.fromisoformat(
            created_at_text.replace(
                "Z",
                "+00:00",
            )
        )
    )

    assert (
        created_at.tzinfo
        is not None
    )

    assert (
        created_at.utcoffset()
        is not None
    )


def test_create_user_invalid_email(
    client: TestClient,
) -> None:

    response = client.post(
        "/api/v1/users",
        json={
            "name": "John",
            "email": "invalid-email",
        },
    )

    assert (
        response.status_code
        == 422
    )


def test_create_user_missing_name(
    client: TestClient,
) -> None:

    response = client.post(
        "/api/v1/users",
        json={
            "email": "john@example.com",
        },
    )

    assert (
        response.status_code
        == 422
    )


def test_create_user_empty_name(
    client: TestClient,
) -> None:

    response = client.post(
        "/api/v1/users",
        json={
            "name": "",
            "email": "john@example.com",
        },
    )

    assert (
        response.status_code
        == 422
    )


def test_create_user_whitespace_name(
    client: TestClient,
) -> None:

    response = client.post(
        "/api/v1/users",
        json={
            "name": "     ",
            "email": "john@example.com",
        },
    )

    assert (
        response.status_code
        == 422
    )


def test_duplicate_email_returns_409(
    client: TestClient,
) -> None:

    payload = {
        "name": "John",
        "email": "john@example.com",
    }

    first_response = client.post(
        "/api/v1/users",
        json=payload,
    )

    second_response = client.post(
        "/api/v1/users",
        json=payload,
    )

    assert (
        first_response.status_code
        == 201
    )

    assert (
        second_response.status_code
        == 409
    )

    assert (
        second_response.json()
        == {
            "detail": (
                "A user with this email "
                "already exists"
            )
        }
    )


def test_get_users_empty(
    client: TestClient,
) -> None:

    response = client.get(
        "/api/v1/users"
    )

    assert (
        response.status_code
        == 200
    )

    body = response.json()

    assert body["items"] == []
    assert body["total"] == 0
    assert body["skip"] == 0
    assert body["limit"] == 10
    assert body["page"] == 1
    assert body["pages"] == 0

    assert (
        body["has_next"]
        is False
    )

    assert (
        body["has_previous"]
        is False
    )


def test_get_users_success(
    client: TestClient,
    sample_users: list[User],
) -> None:

    response = client.get(
        "/api/v1/users"
    )

    assert (
        response.status_code
        == 200
    )

    body = response.json()

    assert (
        body["total"]
        == 25
    )

    assert (
        len(body["items"])
        == 10
    )

    assert (
        body["items"][0]["email"]
        == "user01@example.com"
    )


def test_default_pagination(
    client: TestClient,
    sample_users: list[User],
) -> None:

    response = client.get(
        "/api/v1/users"
    )

    body = response.json()

    assert body["skip"] == 0
    assert body["limit"] == 10
    assert body["page"] == 1
    assert body["pages"] == 3

    assert (
        body["has_previous"]
        is False
    )

    assert (
        body["has_next"]
        is True
    )


def test_custom_pagination(
    client: TestClient,
    sample_users: list[User],
) -> None:

    response = client.get(
        "/api/v1/users"
        "?skip=10&limit=5"
    )

    assert (
        response.status_code
        == 200
    )

    body = response.json()

    assert body["total"] == 25
    assert body["skip"] == 10
    assert body["limit"] == 5
    assert body["page"] == 3
    assert body["pages"] == 5

    assert (
        body["has_previous"]
        is True
    )

    assert (
        body["has_next"]
        is True
    )

    assert (
        len(body["items"])
        == 5
    )

    assert (
        body["items"][0]["email"]
        == "user11@example.com"
    )

    assert (
        body["items"][-1]["email"]
        == "user15@example.com"
    )


def test_second_page(
    client: TestClient,
    sample_users: list[User],
) -> None:

    response = client.get(
        "/api/v1/users"
        "?skip=10&limit=10"
    )

    assert (
        response.status_code
        == 200
    )

    body = response.json()

    assert (
        body["page"]
        == 2
    )

    assert (
        body["items"][0]["email"]
        == "user11@example.com"
    )


def test_pagination_ordering(
    client: TestClient,
    sample_users: list[User],
) -> None:

    response = client.get(
        "/api/v1/users"
        "?skip=0&limit=25"
    )

    assert (
        response.status_code
        == 200
    )

    ids = [
        user["id"]
        for user
        in response.json()[
            "items"
        ]
    ]

    assert (
        ids
        == sorted(ids)
    )


def test_negative_skip_returns_422(
    client: TestClient,
) -> None:

    response = client.get(
        "/api/v1/users?skip=-1"
    )

    assert (
        response.status_code
        == 422
    )


def test_zero_limit_returns_422(
    client: TestClient,
) -> None:

    response = client.get(
        "/api/v1/users?limit=0"
    )

    assert (
        response.status_code
        == 422
    )


def test_limit_above_100_returns_422(
    client: TestClient,
) -> None:

    response = client.get(
        "/api/v1/users?limit=101"
    )

    assert (
        response.status_code
        == 422
    )


def test_background_task_integration(
    client: TestClient,
    mock_query_logger: MagicMock,
) -> None:

    response = client.get(
        "/api/v1/users"
        "?skip=3&limit=7"
    )

    assert (
        response.status_code
        == 200
    )

    mock_query_logger.assert_called_once_with(
        endpoint="/api/v1/users",
        skip=3,
        limit=7,
        log_file=settings.query_log_file,
    )


def test_health_endpoint(
    client: TestClient,
) -> None:

    response = client.get(
        "/health"
    )

    assert (
        response.status_code
        == 200
    )

    assert response.json() == {
        "status": "ok",
    }


def test_unversioned_users_route_not_found(
    client: TestClient,
) -> None:

    response = client.get(
        "/users"
    )

    assert (
        response.status_code
        == 404
    )