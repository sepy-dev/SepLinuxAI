"""Human-readable formatters."""

from __future__ import annotations


def format_bytes(num: int | float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(num) < 1024.0:
            return f"{num:.1f} {unit}"
        num /= 1024.0
    return f"{num:.1f} PB"


def format_percent(value: float) -> str:
    return f"{value:.1f}%"
