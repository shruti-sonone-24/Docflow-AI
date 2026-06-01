import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class WorkflowStepResponse(BaseModel):
    id: int
    step_name: str
    agent_name: str
    input_data: Optional[dict]
    output_data: Optional[dict]
    status: str
    duration_ms: Optional[int]
    created_at: datetime

    model_config = {"from_attributes": True}


class WorkflowRunResponse(BaseModel):
    id: uuid.UUID
    document_id: uuid.UUID
    status: str
    started_at: datetime
    completed_at: Optional[datetime]
    total_cost_usd: Optional[float]
    result_summary: Optional[str]
    steps: list[WorkflowStepResponse]

    model_config = {"from_attributes": True}
