"""systemctl adapter for service management."""

from __future__ import annotations

import logging
import shutil
import subprocess

from archguard.core.models.system import ServiceInfo

logger = logging.getLogger(__name__)


class SystemdAdapter:
    def __init__(self) -> None:
        self._available = shutil.which("systemctl") is not None

    @property
    def available(self) -> bool:
        return self._available

    def _run(self, args: list[str], timeout: int = 30) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )

    def collect_services(self) -> list[ServiceInfo]:
        if not self._available:
            return []

        result = self._run(
            [
                "systemctl",
                "list-units",
                "--type=service",
                "--all",
                "--no-pager",
                "--plain",
                "--no-legend",
            ]
        )
        if result.returncode != 0:
            logger.warning("systemctl list-units failed: %s", result.stderr)
            return []

        services: list[ServiceInfo] = []
        for line in result.stdout.splitlines():
            parts = line.split(None, 4)
            if len(parts) < 5:
                continue
            name, load_state, active_state, sub_state, description = parts
            services.append(
                ServiceInfo(
                    name=name,
                    load_state=load_state,
                    active_state=active_state,
                    sub_state=sub_state,
                    description=description,
                    enabled=self._is_enabled(name),
                )
            )
        return services

    def _is_enabled(self, unit: str) -> bool:
        result = self._run(["systemctl", "is-enabled", unit], timeout=5)
        return result.stdout.strip() == "enabled"

    def restart_service(self, unit: str) -> tuple[bool, str, str]:
        return self._service_action("restart", unit)

    def stop_service(self, unit: str) -> tuple[bool, str, str]:
        return self._service_action("stop", unit)

    def start_service(self, unit: str) -> tuple[bool, str, str]:
        return self._service_action("start", unit)

    def _service_action(self, action: str, unit: str) -> tuple[bool, str, str]:
        if not self._available:
            return False, "", "systemctl not available"
        result = self._run(["systemctl", action, unit])
        ok = result.returncode == 0
        return ok, result.stdout, result.stderr

    def get_status(self, unit: str) -> str:
        if not self._available:
            return "unavailable"
        result = self._run(["systemctl", "is-active", unit], timeout=5)
        return result.stdout.strip() or "unknown"
