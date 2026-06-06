"""HTTP client for local Ollama inference."""

from __future__ import annotations

import logging

import httpx

from archguard.infrastructure.config.settings_loader import OllamaSettings

logger = logging.getLogger(__name__)


class OllamaClient:
    def __init__(self, settings: OllamaSettings) -> None:
        self._settings = settings
        self._client = httpx.Client(
            base_url=settings.host.rstrip("/"),
            timeout=settings.timeout_seconds,
        )

    @property
    def model_name(self) -> str:
        return self._settings.model

    def is_available(self) -> bool:
        try:
            response = self._client.get("/api/tags")
            return response.status_code == 200
        except httpx.HTTPError:
            return False

    def generate(self, prompt: str, system: str | None = None) -> str:
        payload: dict[str, object] = {
            "model": self._settings.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": self._settings.temperature},
        }
        if system:
            payload["system"] = system

        try:
            response = self._client.post("/api/generate", json=payload)
            response.raise_for_status()
            data = response.json()
            return str(data.get("response", "")).strip()
        except httpx.HTTPError as exc:
            logger.error("Ollama request failed: %s", exc)
            raise RuntimeError(f"Ollama request failed: {exc}") from exc

    def close(self) -> None:
        self._client.close()
