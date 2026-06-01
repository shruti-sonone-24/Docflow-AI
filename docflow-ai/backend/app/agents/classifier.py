import json
from typing import Any

from app.agents.base import BaseAgent

CATEGORIES = [
    "invoice", "contract", "support_ticket", "report",
    "memo", "policy", "correspondence", "other",
]

PRIORITIES = ["critical", "high", "medium", "low"]


class ClassifierAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "classifier"

    @property
    def system_prompt(self) -> str:
        return f"""You are a document classification agent for an enterprise document processing system.

Your job is to analyze document content and determine:
1. **category**: One of {json.dumps(CATEGORIES)}
2. **priority**: One of {json.dumps(PRIORITIES)}
3. **confidence**: A float between 0.0 and 1.0 representing your confidence
4. **reasoning**: A brief explanation of why you chose this classification

Respond ONLY with valid JSON matching this schema:
{{
  "category": "<category>",
  "priority": "<priority>",
  "confidence": <float>,
  "reasoning": "<string>"
}}"""

    def _parse_response(self, raw: str) -> dict[str, Any]:
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0].strip()

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            return {
                "category": "other",
                "priority": "medium",
                "confidence": 0.0,
                "reasoning": "Failed to parse AI response",
                "raw_response": raw,
            }

        return {
            "category": data.get("category", "other"),
            "priority": data.get("priority", "medium"),
            "confidence": float(data.get("confidence", 0.5)),
            "reasoning": data.get("reasoning", ""),
        }
