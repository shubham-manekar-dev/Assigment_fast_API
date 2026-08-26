from datetime import datetime

from fastapi.testclient import TestClient

from app.models import User


def test_create_user_success(
    client: TestClient,
) -> None:

    response = client.post(
        "/users",
        json={
            "name": "John Smith",
            "email": "john@example.com",
        },
    )

    assert response.status_code == 201

    body = response.json()

    assert body["name"] == "John Smith"
    assert body["email"] == "john@example.com"


def test_create_user_returns_id(
    client: TestClient,
) -> None:

    response = client.post(
        "/users",
        json={
            "name": "John Smith",
            "email": "john@example.com",
        },
    )

    body = response.json()

    assert response.status_code == 201
    assert isinstance(body["id"], int)
    assert body["id"] > 0


def test_created_at_generated(
    client: TestClient,
) -> None:

    response = client.post(
        "/users",
        json={
            "name": "John Smith",
            "email": "john@example.com",
        },
    )

    assert response.status_code == 201

    created_at_text = response.json()["created_at"]

    created_at = datetime.fromisoformat(
        created_at_text.replace(
            "Z",
            "+00:00",
        )
    )

    assert created_at.tzinfo is not None
    assert created_at.utcoffset() is not None


def test_create_user_invalid_email(
    client: TestClient,
) -> None:

    response = client.post(
        "/users",
        json={
            "name": "John",
            "email": "invalid-email",
        },
    )

    assert response.status_code == 422


def test_create_user_missing_name(
    client: TestClient,
) -> None:

    response = client.post(
        "/users",
        json={
            "email": "john@example.com",
        },
    )

    assert response.status_code == 422


def test_create_user_empty_name(
    client: TestClient,
) -> None:

    response = client.post(
        "/users",
        json={
            "name": "",
            "email": "john@example.com",
        },
    )

    assert response.status_code == 422


def test_create_user_whitespace_name(
    client: TestClient,
) -> None:

    response = client.post(
        "/users",
        json={
            "name": "     ",
            "email": "john@example.com",
        },
    )

    assert response.status_code == 422


def test_duplicate_email_returns_409(
    client: TestClient,
) -> None:

    payload = {
        "name": "John",
        "email": "john@example.com",
    }

    first_response = client.post(
        "/users",
        json=payload,
    )

    second_response = client.post(
        "/users",
        json=payload,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409

    assert second_response.json() == {
        "detail": (
            "A user with this email already exists"
        )
    }


def test_get_users_empty(
    client: TestClient,
) -> None:

    response = client.get("/users")

    assert response.status_code == 200

    body = response.json()

    assert body["items"] == []
    assert body["total"] == 0
    assert body["skip"] == 0
    assert body["limit"] == 10
    assert body["page"] == 1
    assert body["pages"] == 0
    assert body["has_next"] is False
    assert body["has_previous"] is False


def test_get_users_success(
    client: TestClient,
    sample_users: list[User],
) -> None:

    response = client.get("/users")

    assert response.status_code == 200

    body = response.json()

    assert body["total"] == 25
    assert len(body["items"]) == 10

    assert (
        body["items"][0]["email"]
        == "user01@example.com"
    )


def test_default_pagination(
    client: TestClient,
    sample_users: list[User],
) -> None:

    response = client.get("/users")

    body = response.json()

    assert body["skip"] == 0
    assert body["limit"] == 10
    assert body["page"] == 1
    assert body["pages"] == 3
    assert body["has_previous"] is False
    assert body["has_next"] is True


def test_health_endpoint(
    client: TestClient,
) -> None:

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "ok",
    }