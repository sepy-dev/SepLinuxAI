"""Collector interfaces."""

from __future__ import annotations

from typing import Protocol

from archguard.core.models.system import (
    CpuMetrics,
    DiskMetrics,
    MemoryMetrics,
    NetworkMetrics,
    ProcessInfo,
    ServiceInfo,
    SystemSnapshot,
)


class IMetricsCollector(Protocol):
    def collect_cpu(self) -> CpuMetrics: ...
    def collect_memory(self) -> MemoryMetrics: ...
    def collect_disks(self) -> list[DiskMetrics]: ...
    def collect_network(self) -> NetworkMetrics: ...
    def collect_processes(self, limit: int = 15) -> list[ProcessInfo]: ...
    def collect_services(self) -> list[ServiceInfo]: ...


class ILogCollector(Protocol):
    def collect_logs(
        self,
        lines: int = 200,
        unit: str | None = None,
        priority: str | None = None,
    ) -> str: ...


class ISnapshotBuilder(Protocol):
    def build(self, log_lines: int = 200) -> SystemSnapshot: ...
