import json
import pytest

from app.agents.classifier import ClassifierAgent
from app.agents.extractor import ExtractorAgent
from app.agents.router import RouterAgent
from app.agents.responder import ResponderAgent


class TestClassifierAgent:
    def test_parse_valid_json(self):
        agent = ClassifierAgent()
        raw = json.dumps({
            "category": "invoice",
            "priority": "high",
            "confidence": 0.95,
            "reasoning": "Contains invoice number and line items",
        })
        result = agent._parse_response(raw)
        assert result["category"] == "invoice"
        assert result["priority"] == "high"
        assert result["confidence"] == 0.95

    def test_parse_json_in_code_block(self):
        agent = ClassifierAgent()
        raw = '```json\n{"category": "contract", "priority": "medium", "confidence": 0.8, "reasoning": "test"}\n```'
        result = agent._parse_response(raw)
        assert result["category"] == "contract"

    def test_parse_invalid_json(self):
        agent = ClassifierAgent()
        result = agent._parse_response("not json at all")
        assert result["category"] == "other"
        assert result["confidence"] == 0.0


class TestExtractorAgent:
    def test_parse_valid_extraction(self):
        agent = ExtractorAgent()
        raw = json.dumps({
            "vendor": "Acme Corp",
            "invoice_number": "INV-1001",
            "total": "$5,000",
        })
        result = agent._parse_response(raw)
        assert result["extracted_fields"]["vendor"] == "Acme Corp"

    def test_parse_failure(self):
        agent = ExtractorAgent()
        result = agent._parse_response("broken response")
        assert result["parse_error"] is True


class TestRouterAgent:
    def test_parse_valid_routing(self):
        agent = RouterAgent()
        raw = json.dumps({
            "department": "finance",
            "action_required": "approve",
            "urgency": "same_day",
            "requires_human_review": True,
            "auto_actions": ["send_acknowledgment"],
            "escalation_reason": None,
            "reasoning": "High-value invoice needs approval",
        })
        result = agent._parse_response(raw)
        assert result["department"] == "finance"
        assert result["requires_human_review"] is True
        assert "send_acknowledgment" in result["auto_actions"]

    def test_parse_failure_defaults(self):
        agent = RouterAgent()
        result = agent._parse_response("invalid")
        assert result["department"] == "operations"
        assert result["requires_human_review"] is True


class TestResponderAgent:
    def test_parse_valid_response(self):
        agent = ResponderAgent()
        raw = json.dumps({
            "summary": "Invoice processed successfully",
            "detailed_response": "The invoice from Acme Corp has been reviewed...",
            "action_items": ["Approve payment", "File receipt"],
            "tone": "formal",
        })
        result = agent._parse_response(raw)
        assert result["summary"] == "Invoice processed successfully"
        assert len(result["action_items"]) == 2
