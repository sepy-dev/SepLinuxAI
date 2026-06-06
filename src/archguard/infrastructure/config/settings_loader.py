"""Load application settings from TOML and environment."""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class OllamaSettings:
    host: str
    model: str
    timeout_seconds: int
    temperature: float


@dataclass(frozen=True)
class DatabaseSettings:
    path: Path


@dataclass(frozen=True)
class MonitoringSettings:
    top_processes: int
    disk_warning_percent: float
    memory_warning_percent: float
    cpu_warning_percent: float


@dataclass(frozen=True)
class GuiSettings:
    theme: str
    sidebar_width: int
    window_width: int
    window_height: int


@dataclass(frozen=True)
class LoggingSettings:
    level: str
    file: Path
    max_bytes: int
    backup_count: int


@dataclass(frozen=True)
class AppSettings:
    name: str
    version: str
    poll_interval_seconds: int
    log_lines_default: int
    ollama: OllamaSettings
    database: DatabaseSettings
    monitoring: MonitoringSettings
    gui: GuiSettings
    logging: LoggingSettings
    project_root: Path
    safety_rules_path: Path


def _resolve_path(base: Path, value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else base / path


def _find_project_root(start: Path | None = None) -> Path:
    candidates = [start or Path.cwd(), Path(__file__).resolve().parent]
    for base in candidates:
        current = base.resolve()
        for _ in range(8):
            if (current / "config" / "settings.toml").exists():
                return current
            if current.parent == current:
                break
            current = current.parent
    return Path(__file__).resolve().parents[4]


def load_settings(project_root: Path | None = None) -> AppSettings:
    root = project_root or _find_project_root()
    config_path = root / "config" / "settings.toml"

    with config_path.open("rb") as f:
        raw = tomllib.load(f)

    app = raw["app"]
    ollama_raw = raw["ollama"]
    db_raw = raw["database"]
    mon_raw = raw["monitoring"]
    gui_raw = raw["gui"]
    log_raw = raw["logging"]

    return AppSettings(
        name=app["name"],
        version=app["version"],
        poll_interval_seconds=int(app["poll_interval_seconds"]),
        log_lines_default=int(app["log_lines_default"]),
        ollama=OllamaSettings(
            host=os.environ.get("OLLAMA_HOST", ollama_raw["host"]),
            model=os.environ.get("OLLAMA_MODEL", ollama_raw["model"]),
            timeout_seconds=int(ollama_raw["timeout_seconds"]),
            temperature=float(ollama_raw["temperature"]),
        ),
        database=DatabaseSettings(
            path=_resolve_path(
                root,
                os.environ.get("ARCHGUARD_DB_PATH", db_raw["path"]),
            )
        ),
        monitoring=MonitoringSettings(
            top_processes=int(mon_raw["top_processes"]),
            disk_warning_percent=float(mon_raw["disk_warning_percent"]),
            memory_warning_percent=float(mon_raw["memory_warning_percent"]),
            cpu_warning_percent=float(mon_raw["cpu_warning_percent"]),
        ),
        gui=GuiSettings(
            theme=gui_raw["theme"],
            sidebar_width=int(gui_raw["sidebar_width"]),
            window_width=int(gui_raw["window_width"]),
            window_height=int(gui_raw["window_height"]),
        ),
        logging=LoggingSettings(
            level=os.environ.get("ARCHGUARD_LOG_LEVEL", log_raw["level"]),
            file=_resolve_path(root, log_raw["file"]),
            max_bytes=int(log_raw["max_bytes"]),
            backup_count=int(log_raw["backup_count"]),
        ),
        project_root=root,
        safety_rules_path=root / "config" / "safety_rules.toml",
    )
