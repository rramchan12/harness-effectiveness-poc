import json
from pathlib import Path

from harness_poc.runner import _transcript_metrics, _usage_metrics


def test_native_transcript_metrics_count_turns_and_tools() -> None:
    metrics = _transcript_metrics(
        [
            {"type": "assistant.turn_start"},
            {
                "type": "tool.execution_start",
                "timestamp": "2026-01-01T00:00:00Z",
                "data": {
                    "toolCallId": "one",
                    "toolName": "apply_patch",
                    "arguments": "*** Add File: PLAN.md",
                },
            },
            {
                "type": "tool.execution_complete",
                "timestamp": "2026-01-01T00:00:02Z",
                "data": {"toolCallId": "one", "success": True},
            },
            {"type": "assistant.message", "data": {"toolRequests": [{}]}},
        ]
    )

    assert metrics["turns"] == 1
    assert metrics["tool_calls"] == 1
    assert metrics["ceremony_steps"] == 1
    assert metrics["ceremony_seconds"] == 2


def test_copilot_usage_metrics(tmp_path: Path) -> None:
    usage_path = tmp_path / "usage.json"
    usage_path.write_text(
        json.dumps(
            {
                "currentModel": "gpt-5.6-sol",
                "totalNanoAiu": 8_000_000_000,
                "modelMetrics": {
                    "gpt-5.6-sol": {
                        "requests": {"count": 2},
                        "usage": {
                            "inputTokens": 100,
                            "outputTokens": 20,
                            "cacheReadTokens": 30,
                            "cacheWriteTokens": 40,
                        },
                    }
                },
            }
        ),
        encoding="utf-8",
    )

    metrics = _usage_metrics(usage_path)

    assert metrics["tokens_in"] == 100
    assert metrics["tokens_out"] == 20
    assert metrics["ai_credits"] == 8
    assert metrics["cost_usd"] == 0.08
