"""Environment checks for Arch Linux tooling."""

from __future__ import annotations

import logging
import shutil
import subprocess
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class EnvironmentReport:
    python_ok: bool
    systemd_available: bool
    journalctl_available: bool
    ollama_available: bool
    display_available: bool
    warnings: tuple[str, ...]


def check_environment() -> EnvironmentReport:
    warnings: list[str] = []

    python_ok = True
    systemd_available = shutil.which("systemctl") is not None
    journalctl_available = shutil.which("journalctl") is not None
    ollama_available = shutil.which("ollama") is not None

    display = (
        bool(__import__("os").environ.get("DISPLAY"))
        or bool(__import__("os").environ.get("WAYLAND_DISPLAY"))
    )

    if not systemd_available:
        warnings.append("systemctl not found — service management will be limited")
    if not journalctl_available:
        warnings.append("journalctl not found — log analysis will be limited")
    if not ollama_available:
        warnings.append("ollama not found — AI analysis requires Ollama")
    if not display:
        warnings.append("No DISPLAY/WAYLAND_DISPLAY — GUI may not render")

    return EnvironmentReport(
        python_ok=python_ok,
        systemd_available=systemd_available,
        journalctl_available=journalctl_available,
        ollama_available=ollama_available,
        display_available=display,
        warnings=tuple(warnings),
    )


def ollama_model_list() -> list[str]:
    if not shutil.which("ollama"):
        return []
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        if result.returncode != 0:
            return []
        lines = result.stdout.strip().splitlines()[1:]
        return [line.split()[0] for line in lines if line.strip()]
    except (subprocess.TimeoutExpired, OSError) as exc:
        logger.warning("Failed to list Ollama models: %s", exc)
        return []
