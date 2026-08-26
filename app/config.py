import os
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    database_url: str = field(
        default_factory=lambda: os.getenv(
            "DATABASE_URL",
            "sqlite:///./users.db",
        )
    )

    query_log_file: Path = field(
        default_factory=lambda: Path(
            os.getenv(
                "QUERY_LOG_FILE",
                "logs/query.log",
            )
        )
    )


settings = Settings()