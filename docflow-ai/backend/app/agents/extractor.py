import json
from typing import Any

from app.agents.base import BaseAgent


class ExtractorAgent(BaseAgent):

    @property
    def name(self) -> str:
        return "extractor"

    @property
    def system_prompt(self) -> str:
        return """You are a data extraction agent for an enterprise document processing system.

Given a document and its classification, extract structured data. Adapt your extraction schema to the document category:

- **invoice**: Extract vendor, invoice_number, date, line_items, subtotal, tax, total, payment_terms
- **contract**: Extract parties, effective_date, expiration_date, key_terms, obligations, governing_law
- **support_ticket**: Extract customer_name, issue_summary, product, severity, steps_to_reproduce
- **report**: Extract title, author, date, key_findings, recommendations
- **correspondence**: Extract sender, recipient, date, subject, key_points, action_items

For any category, also extract:
- **entities**: Named entities (people, organizations, dates, amounts)
- **key_phrases**: Important phrases or terms

Respond ONLY with valid JSON containing the extracted fields."""

    def _parse_response(self, raw: str) -> dict[str, Any]:
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0].strip()

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            return {"extracted_fields": {}, "raw_response": raw, "parse_error": True}

        return {"extracted_fields": data}
