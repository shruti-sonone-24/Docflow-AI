import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class DocumentCreate(BaseModel):
    title: str
    raw_content: str
    file_type: str = "txt"


class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    assigned_to: Optional[uuid.UUID] = None


class DocumentResponse(BaseModel):
    id: uuid.UUID
    title: str
    file_type: str
    raw_content: str
    status: str
    category: Optional[str]
    priority: Optional[str]
    summary: Optional[str]
    extracted_data: Optional[dict]
    ai_confidence: Optional[float]
    assigned_to: Optional[uuid.UUID]
    uploaded_by: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]
    total: int
    page: int
    page_size: int


class DocumentProcessResponse(BaseModel):
    document_id: uuid.UUID
    workflow_run_id: uuid.UUID
    status: str
    message: str
