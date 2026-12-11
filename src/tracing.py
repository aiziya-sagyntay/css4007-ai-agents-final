"""Privacy-conscious execution tracing for GradPath."""

import json
import re
from pathlib import Path


SAFE_EVENTS = {
    "goal_received",
    "plan_created",
    "step_started",
    "step_completed",
    "step_failed",
    "tool_call",
    "plan_revised",
    "api_retry",
    "agent_stopped",
}

SAFE_ARGUMENT_FIELDS = {
    "country", "field", "language",
    "program_id", "first_id", "second_id",
}


def safe_identifier(value):
    """Allow only short technical identifiers."""
    if (
        isinstance(value, str)
        and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]{0,63}", value)
    ):
        return value
    return "[REDACTED]"


def safe_stop_reason(value):
    """Keep only recognized termination reasons."""
    if value in (
        "All planned steps completed",
        "Some information was unavailable",
    ):
        return value

    if isinstance(value, str) and re.fullmatch(
        r"Execution stopped: [A-Za-z_][A-Za-z_0-9]{0,63}",
        value
    ):
        return value

    return "Other termination reason"


def build_trace_report(workflow_result):
    """Build a report without raw user or tool data."""

    if not isinstance(workflow_result, dict):
        raise ValueError("Invalid workflow result.")

    state = workflow_result.get("state")

    if not isinstance(state, dict):
        raise ValueError("Missing workflow state.")

    raw_events = state.get("trace", [])
    steps = state.get("plan", [])

    if not isinstance(raw_events, list):
        raise ValueError("Invalid execution trace.")

    if not isinstance(steps, list):
        raise ValueError("Invalid execution plan.")

    events = []

    for index, raw in enumerate(raw_events, 1):
        if not isinstance(raw, dict):
            continue

        name = raw.get("event")
        if name not in SAFE_EVENTS:
            name = "other_event"

        event = {
            "sequence": index,
            "event": name
        }

        if type(raw.get("step")) is int:
            event["step_index"] = raw["step"]

        if name == "plan_created":
            if type(raw.get("steps")) is int:
                event["step_count"] = raw["steps"]

        if name == "tool_call":
            event["tool"] = safe_identifier(
                raw.get("tool")
            )
            outcome = raw.get("outcome")
            event["outcome"] = (
                outcome
                if outcome in ("ok", "missing_or_error")
                else "other"
            )

            args = raw.get("arguments", {})
            if isinstance(args, dict):
                event["argument_fields"] = sorted(
                    set(args) & SAFE_ARGUMENT_FIELDS
                )

        if name == "api_retry":
            event["error_type"] = safe_identifier(
                raw.get("error")
            )
            if type(raw.get("attempt")) is int:
                event["attempt"] = raw["attempt"]

        if name == "plan_revised":
            event["reason"] = "missing_data_or_tool_error"

        if name == "agent_stopped":
            status = raw.get("status")
            event["status"] = (
                status if status in
                ("completed", "partial", "failed")
                else "unknown"
            )

        events.append(event)

    verification = workflow_result.get("verification", {})
    if not isinstance(verification, dict):
        verification = {}

    issues = verification.get("issues", [])
    if not isinstance(issues, list):
        issues = []

    return {
        "status": workflow_result.get("status"),
        "stop_reason": safe_stop_reason(
            state.get("stop_reason")
        ),
        "rounds": workflow_result.get("rounds"),
        "tool_call_count": sum(
            e["event"] == "tool_call" for e in events
        ),
        "error_count": len(state.get("errors", [])),
        "plan": [
            {
                "step": i,
                "status": step.get("status", "unknown")
            }
            for i, step in enumerate(steps, 1)
            if isinstance(step, dict)
        ],
        "verification": {
            "passed": verification.get("passed"),
            "issues": [
                safe_identifier(issue)
                for issue in issues
            ]
        },
        "events": events,
    }


def save_trace_report(workflow_result, filepath):
    """Save a sanitized execution report to JSON."""

    path = Path(filepath)

    if path.suffix.lower() != ".json":
        raise ValueError("Trace file must end with .json")

    report = build_trace_report(workflow_result)

    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    return path
