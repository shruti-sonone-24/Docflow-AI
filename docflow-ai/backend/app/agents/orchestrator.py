import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.classifier import ClassifierAgent
from app.agents.extractor import ExtractorAgent
from app.agents.router import RouterAgent
from app.agents.responder import ResponderAgent
from app.models.document import Document, DocumentEvent
from app.models.workflow import WorkflowRun, WorkflowStep


class WorkflowOrchestrator:
    """Orchestrates the multi-agent document processing pipeline.

    Pipeline stages:
    1. Classification — categorize and prioritize the document
    2. Extraction — pull structured data based on category
    3. Routing — agentic decision on where/how to process
    4. Response — generate appropriate output based on all context
    """

    def __init__(self):
        self.classifier = ClassifierAgent()
        self.extractor = ExtractorAgent()
        self.router = RouterAgent()
        self.responder = ResponderAgent()

    async def process_document(self, document: Document, db: AsyncSession) -> WorkflowRun:
        workflow_run = WorkflowRun(document_id=document.id, status="running")
        db.add(workflow_run)
        await db.flush()

        context: dict[str, Any] = {}

        try:
            # Stage 1: Classification
            classification = await self._run_step(
                db, workflow_run.id, "classify", self.classifier,
                document.raw_content, context,
            )
            context["category"] = classification["category"]
            context["priority"] = classification["priority"]
            context["confidence"] = classification["confidence"]

            document.category = classification["category"]
            document.priority = classification["priority"]
            document.ai_confidence = classification["confidence"]
            document.status = "classified"
            await self._log_event(db, document.id, "classified", classification["reasoning"])

            # Stage 2: Extraction
            extraction = await self._run_step(
                db, workflow_run.id, "extract", self.extractor,
                document.raw_content, context,
            )
            context["extracted_data"] = extraction["extracted_fields"]
            document.extracted_data = extraction["extracted_fields"]
            document.status = "extracted"
            await self._log_event(db, document.id, "extracted", "Structured data extracted")

            # Stage 3: Routing (agentic decision-making)
            routing = await self._run_step(
                db, workflow_run.id, "route", self.router,
                document.raw_content, context,
            )
            context["routing"] = routing
            document.status = "routed"
            await self._log_event(
                db, document.id, "routed",
                f"Routed to {routing['department']} — {routing['action_required']}",
                metadata_json=routing,
            )

            # Stage 4: Response generation
            response = await self._run_step(
                db, workflow_run.id, "respond", self.responder,
                document.raw_content, context,
            )
            document.summary = response["summary"]
            document.status = "processed"
            await self._log_event(db, document.id, "processed", response["summary"])

            workflow_run.status = "completed"
            workflow_run.completed_at = datetime.now(timezone.utc)
            workflow_run.result_summary = response["summary"]

        except Exception as e:
            workflow_run.status = "failed"
            workflow_run.completed_at = datetime.now(timezone.utc)
            workflow_run.result_summary = f"Pipeline failed: {str(e)}"
            document.status = "failed"
            await self._log_event(db, document.id, "error", str(e))

        await db.flush()
        return workflow_run

    async def _run_step(
        self,
        db: AsyncSession,
        workflow_run_id: uuid.UUID,
        step_name: str,
        agent: Any,
        content: str,
        context: dict[str, Any],
    ) -> dict[str, Any]:
        step = WorkflowStep(
            workflow_run_id=workflow_run_id,
            step_name=step_name,
            agent_name=agent.name,
            input_data={"content_length": len(content), "context_keys": list(context.keys())},
            status="running",
        )
        db.add(step)
        await db.flush()

        result = await agent.invoke(content, context)

        meta = result.pop("_meta", {})
        step.output_data = result
        step.status = "completed"
        step.duration_ms = meta.get("duration_ms")
        await db.flush()

        return result

    async def _log_event(
        self,
        db: AsyncSession,
        document_id: uuid.UUID,
        event_type: str,
        description: str,
        metadata_json: dict | None = None,
    ):
        event = DocumentEvent(
            document_id=document_id,
            event_type=event_type,
            description=description,
            metadata_json=metadata_json,
        )
        db.add(event)
        await db.flush()
