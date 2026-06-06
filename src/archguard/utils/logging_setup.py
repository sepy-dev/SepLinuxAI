"""Logging configuration."""

from __future__ import annotations

import logging
import logging.config
from pathlib import Path


def setup_logging(config_path: Path | None = None, log_file: Path | None = None) -> None:
    """Configure application logging."""
    del config_path  # reserved for future dictConfig from TOML
    log_file.parent.mkdir(parents=True, exist_ok=True) if log_file else None

    handlers: list[logging.Handler] = [
        logging.StreamHandler(),
    ]
    if log_file:
        from logging.handlers import RotatingFileHandler

        handlers.append(
            RotatingFileHandler(
                log_file,
                maxBytes=5_242_880,
                backupCount=3,
                encoding="utf-8",
            )
        )

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=handlers,
        force=True,
    )
    logging.getLogger("archguard").setLevel(logging.DEBUG)
    logging.getLogger("httpx").setLevel(logging.WARNING)
