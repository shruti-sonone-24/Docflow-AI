import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.workflow import WorkflowRun
from app.schemas.workflow import WorkflowRunResponse

router = APIRouter(prefix="/workflows", tags=["Workflows"])


@router.get("/{workflow_id}", response_model=WorkflowRunResponse)
async def get_workflow_run(
    workflow_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(WorkflowRun)
        .options(selectinload(WorkflowRun.steps))
        .where(WorkflowRun.id == workflow_id)
    )
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow run not found")
    return WorkflowRunResponse.model_validate(run)


@router.get("/document/{document_id}", response_model=list[WorkflowRunResponse])
async def get_document_workflows(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(WorkflowRun)
        .options(selectinload(WorkflowRun.steps))
        .where(WorkflowRun.document_id == document_id)
        .order_by(WorkflowRun.started_at.desc())
    )
    runs = result.scalars().all()
    return [WorkflowRunResponse.model_validate(r) for r in runs]
