import json
from typing import Any

from app.agents.base import BaseAgent


class RouterAgent(BaseAgent):
    """Agentic decision-maker that determines next actions for a document.

    This is the core 'agentic' component: rather than following a fixed script,
    it evaluates the document context and autonomously decides the routing path,
    required approvals, and escalation needs.
    """

    @property
    def name(self) -> str:
        return "router"

    @property
    def system_prompt(self) -> str:
        return """You are an intelligent routing agent for an enterprise document workflow system.

You receive a classified and extracted document and must make autonomous decisions about:

1. **department**: Which department should handle this (finance, legal, support, operations, management)
2. **action_required**: What action is needed (review, approve, respond, archive, escalate)
3. **urgency**: How quickly this needs attention (immediate, same_day, within_week, no_rush)
4. **requires_human_review**: Boolean — does this need human oversight or can it be auto-processed?
5. **auto_actions**: List of automated actions to take (e.g., ["send_acknowledgment", "create_task", "flag_compliance"])
6. **escalation_reason**: If escalated, explain why (null if not escalated)
7. **reasoning**: Your decision-making rationale

Decision guidelines:
- Critical priority or amounts > $50,000 always require human review
- Contracts always need legal department routing
- Support tickets with severity "critical" get immediate urgency
- Invoices with discrepancies get flagged for finance review
- Documents with low AI confidence (< 0.7) should require human review

Respond ONLY with valid JSON matching the schema above."""

    def _parse_response(self, raw: str) -> dict[str, Any]:
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0].strip()

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            return {
                "department": "operations",
                "action_required": "review",
                "urgency": "within_week",
                "requires_human_review": True,
                "auto_actions": [],
                "escalation_reason": "Failed to parse routing decision",
                "reasoning": "Defaulting to manual review due to parse failure",
            }

        return {
            "department": data.get("department", "operations"),
            "action_required": data.get("action_required", "review"),
            "urgency": data.get("urgency", "within_week"),
            "requires_human_review": data.get("requires_human_review", True),
            "auto_actions": data.get("auto_actions", []),
            "escalation_reason": data.get("escalation_reason"),
            "reasoning": data.get("reasoning", ""),
        }
