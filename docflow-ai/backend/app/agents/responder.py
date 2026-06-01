import json
from typing import Any

from app.agents.base import BaseAgent


class ResponderAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "responder"

    @property
    def system_prompt(self) -> str:
        return """You are a response generation agent for an enterprise document workflow system.

Given a document, its classification, extracted data, and routing decision, generate an appropriate response or summary.

Depending on the document type and routing:
- **Support tickets**: Draft a professional acknowledgment or initial response
- **Invoices**: Generate a processing summary with any flagged discrepancies
- **Contracts**: Produce a clause summary highlighting key obligations and risks
- **Correspondence**: Draft a reply or summary memo
- **Other**: Generate an executive summary

Your response must include:
1. **summary**: A concise executive summary (2-3 sentences)
2. **detailed_response**: The full generated response or analysis
3. **action_items**: List of recommended next steps
4. **tone**: The tone used (formal, empathetic, urgent, informational)

Respond ONLY with valid JSON matching the schema above."""

    def _parse_response(self, raw: str) -> dict[str, Any]:
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0].strip()

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            return {
                "summary": "Response generation encountered an error.",
                "detailed_response": raw,
                "action_items": ["Manual review required"],
                "tone": "informational",
            }

        return {
            "summary": data.get("summary", ""),
            "detailed_response": data.get("detailed_response", ""),
            "action_items": data.get("action_items", []),
            "tone": data.get("tone", "informational"),
        }
