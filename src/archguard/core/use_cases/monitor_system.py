"""Collect current system snapshot."""

from __future__ import annotations

from archguard.core.collector.snapshot_builder import SnapshotBuilder
from archguard.core.models.system import SystemSnapshot


class MonitorSystemUseCase:
    def __init__(self, snapshot_builder: SnapshotBuilder) -> None:
        self._builder = snapshot_builder

    def execute(self, log_lines: int = 200) -> SystemSnapshot:
        return self._builder.build(log_lines=log_lines)
