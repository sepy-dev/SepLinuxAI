"""Aggregates all collectors into a unified SystemSnapshot."""

from __future__ import annotations

import logging

from archguard.core.models.system import SystemSnapshot
from archguard.infrastructure.system.journal_adapter import JournalAdapter
from archguard.infrastructure.system.psutil_adapter import PsutilAdapter
from archguard.infrastructure.system.systemd_adapter import SystemdAdapter

logger = logging.getLogger(__name__)


class SnapshotBuilder:
    def __init__(
        self,
        psutil_adapter: PsutilAdapter,
        systemd_adapter: SystemdAdapter,
        journal_adapter: JournalAdapter,
        top_processes: int = 15,
    ) -> None:
        self._psutil = psutil_adapter
        self._systemd = systemd_adapter
        self._journal = journal_adapter
        self._top_processes = top_processes

    def build(self, log_lines: int = 200) -> SystemSnapshot:
        snapshot = SystemSnapshot()
        try:
            snapshot.cpu = self._psutil.collect_cpu()
        except Exception as exc:
            logger.error("CPU collection failed: %s", exc)
        try:
            snapshot.memory = self._psutil.collect_memory()
        except Exception as exc:
            logger.error("Memory collection failed: %s", exc)
        try:
            snapshot.disks = self._psutil.collect_disks()
        except Exception as exc:
            logger.error("Disk collection failed: %s", exc)
        try:
            snapshot.network = self._psutil.collect_network()
        except Exception as exc:
            logger.error("Network collection failed: %s", exc)
        try:
            snapshot.processes = self._psutil.collect_processes(self._top_processes)
        except Exception as exc:
            logger.error("Process collection failed: %s", exc)
        try:
            snapshot.services = self._systemd.collect_services()
        except Exception as exc:
            logger.error("Service collection failed: %s", exc)
        try:
            snapshot.log_excerpt = self._journal.collect_logs(
                lines=log_lines, priority="warning"
            )
        except Exception as exc:
            logger.error("Log collection failed: %s", exc)
        return snapshot
