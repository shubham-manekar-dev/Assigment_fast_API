from fastapi.testclient import TestClient

from app.models import User
from app.services import calculate_pagination


def test_custom_pagination(
    client: TestClient,
    sample_users: list[User],
) -> None:

    response = client.get(
        "/users?skip=10&limit=5"
    )

    assert response.status_code == 200

    body = response.json()

    assert body["total"] == 25
    assert body["skip"] == 10
    assert body["limit"] == 5
    assert body["page"] == 3
    assert body["pages"] == 5
    assert body["has_previous"] is True
    assert body["has_next"] is True

    assert len(body["items"]) == 5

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
        "/users?skip=10&limit=10"
    )

    assert response.status_code == 200

    body = response.json()

    assert body["page"] == 2

    assert (
        body["items"][0]["email"]
        == "user11@example.com"
    )


def test_pagination_ordering(
    client: TestClient,
    sample_users: list[User],
) -> None:

    response = client.get(
        "/users?skip=0&limit=25"
    )

    assert response.status_code == 200

    ids = [
        user["id"]
        for user in response.json()["items"]
    ]

    assert ids == sorted(ids)


def test_negative_skip_returns_422(
    client: TestClient,
) -> None:

    response = client.get(
        "/users?skip=-1"
    )

    assert response.status_code == 422


def test_zero_limit_returns_422(
    client: TestClient,
) -> None:

    response = client.get(
        "/users?limit=0"
    )

    assert response.status_code == 422


def test_limit_above_100_returns_422(
    client: TestClient,
) -> None:

    response = client.get(
        "/users?limit=101"
    )

    assert response.status_code == 422


def test_pagination_calculation() -> None:
    pagination = calculate_pagination(
        total=25,
        skip=10,
        limit=10,
    )

    assert pagination["total"] == 25
    assert pagination["page"] == 2
    assert pagination["pages"] == 3
    assert pagination["has_next"] is True
    assert pagination["has_previous"] is True

def test_empty_pagination_calculation() -> None:
    pagination = calculate_pagination(
        total=0,
        skip=0,
        limit=10,
    )

    assert pagination["page"] == 1
    assert pagination["pages"] == 0
    assert pagination["has_next"] is False
    assert pagination["has_previous"] is False