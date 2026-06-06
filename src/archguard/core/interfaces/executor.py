"""Executor interface."""

from __future__ import annotations

from typing import Protocol

from archguard.core.models.actions import ActionRequest, ActionResult


class IActionExecutor(Protocol):
    def execute(self, request: ActionRequest) -> ActionResult: ...
