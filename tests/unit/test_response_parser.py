from archguard.core.ai.response_parser import ResponseParser


def test_parses_json_response() -> None:
    raw = """{
        "summary": "System is healthy",
        "issues": ["High CPU"],
        "recommendations": [{
            "title": "Check top process",
            "explanation": "A process is using CPU",
            "proposed_action": "Inspect process list",
            "risk_level": "low",
            "severity": "warning"
        }]
    }"""
    result = ResponseParser().parse(raw, "test-model", 100)
    assert result.summary == "System is healthy"
    assert len(result.issues) == 1
    assert len(result.recommendations) == 1
    assert result.recommendations[0].title == "Check top process"
