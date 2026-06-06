"""psutil-based system metrics adapter."""

from __future__ import annotations

import logging
import os

import psutil

from archguard.core.models.system import (
    CpuMetrics,
    DiskMetrics,
    MemoryMetrics,
    NetworkMetrics,
    ProcessInfo,
)

logger = logging.getLogger(__name__)


class PsutilAdapter:
    def collect_cpu(self) -> CpuMetrics:
        per_cpu = psutil.cpu_percent(interval=0.5, percpu=True)
        load = os.getloadavg() if hasattr(os, "getloadavg") else (0.0, 0.0, 0.0)
        return CpuMetrics(
            percent=psutil.cpu_percent(interval=None),
            per_cpu=tuple(per_cpu),
            load_avg=load,
            core_count=psutil.cpu_count(logical=True) or 1,
        )

    def collect_memory(self) -> MemoryMetrics:
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        return MemoryMetrics(
            total_bytes=mem.total,
            used_bytes=mem.used,
            available_bytes=mem.available,
            percent=mem.percent,
            swap_total_bytes=swap.total,
            swap_used_bytes=swap.used,
            swap_percent=swap.percent,
        )

    def collect_disks(self) -> list[DiskMetrics]:
        disks: list[DiskMetrics] = []
        for part in psutil.disk_partitions(all=False):
            if part.fstype in ("", "squashfs"):
                continue
            try:
                usage = psutil.disk_usage(part.mountpoint)
            except PermissionError:
                logger.debug("Permission denied for %s", part.mountpoint)
                continue
            disks.append(
                DiskMetrics(
                    mountpoint=part.mountpoint,
                    device=part.device,
                    fstype=part.fstype,
                    total_bytes=usage.total,
                    used_bytes=usage.used,
                    free_bytes=usage.free,
                    percent=usage.percent,
                )
            )
        return disks

    def collect_network(self) -> NetworkMetrics:
        counters = psutil.net_io_counters()
        return NetworkMetrics(
            bytes_sent=counters.bytes_sent,
            bytes_recv=counters.bytes_recv,
            packets_sent=counters.packets_sent,
            packets_recv=counters.packets_recv,
            errin=counters.errin,
            errout=counters.errout,
        )

    def collect_processes(self, limit: int = 15) -> list[ProcessInfo]:
        processes: list[ProcessInfo] = []
        for proc in psutil.process_iter(
            ["pid", "name", "username", "cpu_percent", "memory_percent", "status", "cmdline"]
        ):
            try:
                info = proc.info
                cmdline = " ".join(info.get("cmdline") or []) or info.get("name", "")
                processes.append(
                    ProcessInfo(
                        pid=int(info["pid"]),
                        name=str(info.get("name") or ""),
                        username=str(info.get("username") or ""),
                        cpu_percent=float(info.get("cpu_percent") or 0.0),
                        memory_percent=float(info.get("memory_percent") or 0.0),
                        status=str(info.get("status") or ""),
                        cmdline=cmdline[:200],
                    )
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        processes.sort(key=lambda p: (p.cpu_percent, p.memory_percent), reverse=True)
        return processes[:limit]
