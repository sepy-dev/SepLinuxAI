"""Parse LLM responses into typed AnalysisResult."""

from __future__ import annotations

import json
import logging
import re

from archguard.core.models.analysis import AnalysisResult, Recommendation, RiskLevel, Severity

logger = logging.getLogger(__name__)


class ResponseParser:
    def parse(self, raw: str, model_name: str = "", duration_ms: int = 0) -> AnalysisResult:
        cleaned = self._extract_json(raw)
        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            logger.warning("Failed to parse AI JSON, using fallback")
            return AnalysisResult(
                summary=raw[:500] or "Analysis unavailable",
                issues=[],
                recommendations=[],
                raw_response=raw,
                model_name=model_name,
                duration_ms=duration_ms,
            )

        recommendations: list[Recommendation] = []
        for item in data.get("recommendations", []):
            try:
                recommendations.append(
                    Recommendation(
                        title=str(item.get("title", "Recommendation")),
                        explanation=str(item.get("explanation", "")),
                        proposed_action=str(item.get("proposed_action", "")),
                        risk_level=self._parse_risk(item.get("risk_level", "low")),
                        severity=self._parse_severity(item.get("severity", "info")),
                    )
                )
            except (TypeError, ValueError) as exc:
                logger.debug("Skipping malformed recommendation: %s", exc)

        return AnalysisResult(
            summary=str(data.get("summary", "")),
            issues=[str(i) for i in data.get("issues", [])],
            recommendations=recommendations,
            raw_response=raw,
            model_name=model_name,
            duration_ms=duration_ms,
        )

    def _extract_json(self, raw: str) -> str:
        text = raw.strip()
        fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
        if fence:
            return fence.group(1)
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return text[start : end + 1]
        return text

    def _parse_risk(self, value: str) -> RiskLevel:
        try:
            return RiskLevel(str(value).lower())
        except ValueError:
            return RiskLevel.LOW

    def _parse_severity(self, value: str) -> Severity:
        try:
            return Severity(str(value).lower())
        except ValueError:
            return Severity.INFO
