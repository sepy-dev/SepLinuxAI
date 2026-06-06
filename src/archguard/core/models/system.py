"""Typed models for system metrics and snapshots."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class CpuMetrics:
    percent: float
    per_cpu: tuple[float, ...]
    load_avg: tuple[float, float, float]
    core_count: int


@dataclass(frozen=True)
class MemoryMetrics:
    total_bytes: int
    used_bytes: int
    available_bytes: int
    percent: float
    swap_total_bytes: int
    swap_used_bytes: int
    swap_percent: float


@dataclass(frozen=True)
class DiskMetrics:
    mountpoint: str
    device: str
    fstype: str
    total_bytes: int
    used_bytes: int
    free_bytes: int
    percent: float


@dataclass(frozen=True)
class NetworkMetrics:
    bytes_sent: int
    bytes_recv: int
    packets_sent: int
    packets_recv: int
    errin: int
    errout: int


@dataclass(frozen=True)
class ProcessInfo:
    pid: int
    name: str
    username: str
    cpu_percent: float
    memory_percent: float
    status: str
    cmdline: str


@dataclass(frozen=True)
class ServiceInfo:
    name: str
    load_state: str
    active_state: str
    sub_state: str
    description: str
    enabled: bool


@dataclass
class SystemSnapshot:
    timestamp: datetime = field(default_factory=utc_now)
    cpu: CpuMetrics | None = None
    memory: MemoryMetrics | None = None
    disks: list[DiskMetrics] = field(default_factory=list)
    network: NetworkMetrics | None = None
    processes: list[ProcessInfo] = field(default_factory=list)
    services: list[ServiceInfo] = field(default_factory=list)
    log_excerpt: str = ""
