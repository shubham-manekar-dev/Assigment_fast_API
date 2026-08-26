import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path


logger = logging.getLogger(__name__)


def log_query(
    endpoint: str,
    skip: int,
    limit: int,
    log_file: str | Path,
) -> None:
    """
    Simulate background processing and append query information
    as one JSON object per line.
    """

    time.sleep(2)

    path = Path(log_file)

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    log_entry = {
        "timestamp": (
            datetime.now(timezone.utc)
            .isoformat()
            .replace("+00:00", "Z")
        ),
        "endpoint": endpoint,
        "skip": skip,
        "limit": limit,
    }

    with path.open(
        mode="a",
        encoding="utf-8",
    ) as file:
        file.write(
            json.dumps(log_entry) + "\n"
        )

    logger.info(
        "Background query log completed for endpoint %s",
        endpoint,
    )