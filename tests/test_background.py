import json
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.background import log_query
from app.config import settings


def test_background_logger(
    tmp_path: Path,
) -> None:

    log_file = tmp_path / "query.log"

    with patch(
        "app.background.time.sleep"
    ):
        log_query(
            endpoint="/users",
            skip=10,
            limit=20,
            log_file=log_file,
        )

        log_query(
            endpoint="/users",
            skip=20,
            limit=20,
            log_file=log_file,
        )

    assert log_file.exists()

    lines = log_file.read_text(
        encoding="utf-8"
    ).splitlines()

    assert len(lines) == 2

    first_entry = json.loads(lines[0])
    second_entry = json.loads(lines[1])

    assert first_entry["endpoint"] == "/users"
    assert first_entry["skip"] == 10
    assert first_entry["limit"] == 20
    assert "timestamp" in first_entry

    assert second_entry["skip"] == 20


def test_background_sleep_is_mocked(
    tmp_path: Path,
) -> None:

    log_file = tmp_path / "query.log"

    with patch(
        "app.background.time.sleep"
    ) as mock_sleep:

        log_query(
            endpoint="/users",
            skip=0,
            limit=10,
            log_file=log_file,
        )

    mock_sleep.assert_called_once_with(2)


def test_background_task_integration(
    client: TestClient,
) -> None:

    with patch(
        "app.main.log_query"
    ) as mock_logger:

        response = client.get(
            "/users?skip=3&limit=7"
        )

    assert response.status_code == 200

    mock_logger.assert_called_once_with(
        endpoint="/users",
        skip=3,
        limit=7,
        log_file=settings.query_log_file,
    )