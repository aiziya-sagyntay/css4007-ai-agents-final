"""Execution state and trace management for GradPath."""

from dataclasses import dataclass, field, asdict


@dataclass
class PlanStep:
    description: str
    status: str = "pending"
    result: str | None = None


@dataclass
class AgentState:
    goal: str
    plan: list[PlanStep] = field(default_factory=list)
    trace: list[dict] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    status: str = "planning"
    stop_reason: str | None = None

    def __post_init__(self):
        if not isinstance(self.goal, str) or not self.goal.strip():
            raise ValueError("Agent goal cannot be empty.")
        self.goal = self.goal.strip()
        self.trace.append({"event": "goal_received"})

    def set_plan(self, descriptions):
        if not isinstance(descriptions, list) or not descriptions:
            raise ValueError("Plan must contain steps.")
        if not all(
            isinstance(s, str) and s.strip()
            for s in descriptions
        ):
            raise ValueError("Invalid plan step.")

        self.plan = [
            PlanStep(description=s.strip())
            for s in descriptions
        ]
        self.status = "running"
        self.trace.append({
            "event": "plan_created",
            "steps": len(self.plan)
        })

    def start_step(self, index):
        step = self.plan[index]
        if step.status != "pending":
            raise ValueError("Step is not pending.")
        step.status = "in_progress"
        self.trace.append({
            "event": "step_started",
            "step": index
        })

    def complete_step(self, index, result):
        step = self.plan[index]
        if step.status != "in_progress":
            raise ValueError("Step is not in progress.")
        step.status = "completed"
        step.result = str(result)[:300]
        self.trace.append({
            "event": "step_completed",
            "step": index
        })

    def fail_step(self, index, error):
        step = self.plan[index]
        if step.status != "in_progress":
            raise ValueError("Step is not in progress.")
        step.status = "failed"
        step.result = str(error)[:300]
        self.errors.append(str(error)[:300])
        self.trace.append({
            "event": "step_failed",
            "step": index
        })

    def record_tool(self, name, arguments, outcome, summary=""):
        # Do not store credentials in execution traces.
        safe_arguments = {}
        for key, value in arguments.items():
            if any(word in key.lower() for word in
                   ("key", "token", "secret", "password")):
                safe_arguments[key] = "[REDACTED]"
            else:
                safe_arguments[key] = str(value)[:120]

        self.trace.append({
            "event": "tool_call",
            "tool": name,
            "arguments": safe_arguments,
            "outcome": outcome,
            "summary": str(summary)[:300]
        })

    def finish(self, status, reason):
        if status not in ("completed", "partial", "failed"):
            raise ValueError("Invalid final status.")
        self.status = status
        self.stop_reason = reason
        self.trace.append({
            "event": "agent_stopped",
            "status": status,
            "reason": reason
        })

    def snapshot(self):
        return asdict(self)
