"""Retrieve action history."""

from __future__ import annotations

from archguard.core.memory.memory_service import MemoryService
from archguard.core.models.memory import HistoryEntry


class GetActionHistoryUseCase:
    def __init__(self, memory: MemoryService) -> None:
        self._memory = memory

    def execute(self, limit: int = 50) -> list[HistoryEntry]:
        return self._memory.get_action_history(limit)
