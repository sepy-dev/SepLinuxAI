"""journalctl adapter for log collection."""

from __future__ import annotations

import logging
import shutil
import subprocess

logger = logging.getLogger(__name__)


class JournalAdapter:
    def __init__(self) -> None:
        self._available = shutil.which("journalctl") is not None

    @property
    def available(self) -> bool:
        return self._available

    def collect_logs(
        self,
        lines: int = 200,
        unit: str | None = None,
        priority: str | None = None,
    ) -> str:
        if not self._available:
            return "journalctl not available on this system."

        cmd = ["journalctl", "--no-pager", "-n", str(lines)]
        if unit:
            cmd.extend(["-u", unit])
        if priority:
            cmd.extend(["-p", priority])

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
        except (subprocess.TimeoutExpired, OSError) as exc:
            logger.error("journalctl failed: %s", exc)
            return f"Failed to read logs: {exc}"

        if result.returncode != 0:
            return result.stderr or "journalctl returned an error"
        return result.stdout
