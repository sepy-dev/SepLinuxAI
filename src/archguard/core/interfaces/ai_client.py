"""LLM client interface."""

from __future__ import annotations

from typing import Protocol


class ILLMClient(Protocol):
    @property
    def model_name(self) -> str: ...

    def generate(self, prompt: str, system: str | None = None) -> str: ...

    def is_available(self) -> bool: ...
