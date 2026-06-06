#!/usr/bin/env python3
"""CLI test: collect system snapshot without GUI."""

from __future__ import annotations

import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from archguard.app import create_context  # noqa: E402


def main() -> int:
    ctx = create_context(ROOT)
    snapshot = ctx.monitor.execute()
    data = {
        "timestamp": snapshot.timestamp.isoformat(),
        "cpu_percent": snapshot.cpu.percent if snapshot.cpu else None,
        "memory_percent": snapshot.memory.percent if snapshot.memory else None,
        "disks": len(snapshot.disks),
        "processes": [asdict(p) for p in snapshot.processes[:5]],
        "services": len(snapshot.services),
        "log_lines": len(snapshot.log_excerpt.splitlines()),
    }
    print(json.dumps(data, indent=2))
    ctx.ollama.close()
    ctx.database.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
