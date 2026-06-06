"""Validator interface."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from archguard.core.models.actions import ActionRequest


@dataclass(frozen=True)
class ValidationResult:
    allowed: bool
    reason: str = ""


class ICommandValidator(Protocol):
    def validate(self, request: ActionRequest) -> ValidationResult: ...
