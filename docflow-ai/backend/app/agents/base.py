import time
from abc import ABC, abstractmethod
from typing import Any

import anthropic

from app.config import get_settings

settings = get_settings()


class BaseAgent(ABC):
    """Base class for all AI agents in the workflow pipeline."""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.ai_model
        self.max_tokens = settings.ai_max_tokens

    @property
    @abstractmethod
    def name(self) -> str:
        ...

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        ...

    async def invoke(self, content: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        start = time.monotonic()
        prompt = self._build_prompt(content, context or {})

        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=self.system_prompt,
            messages=[{"role": "user", "content": prompt}],
        )

        duration_ms = int((time.monotonic() - start) * 1000)
        result = self._parse_response(response.content[0].text)
        result["_meta"] = {
            "agent": self.name,
            "model": self.model,
            "duration_ms": duration_ms,
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        }
        return result

    def _build_prompt(self, content: str, context: dict[str, Any]) -> str:
        parts = []
        if context:
            parts.append(f"Context from previous steps:\n{self._format_context(context)}\n")
        parts.append(f"Document content:\n{content}")
        return "\n".join(parts)

    @abstractmethod
    def _parse_response(self, raw: str) -> dict[str, Any]:
        ...

    @staticmethod
    def _format_context(context: dict[str, Any]) -> str:
        lines = []
        for key, value in context.items():
            if key.startswith("_"):
                continue
            lines.append(f"- {key}: {value}")
        return "\n".join(lines)
