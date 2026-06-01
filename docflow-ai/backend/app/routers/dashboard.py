from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.document import Document
from app.models.workflow import WorkflowRun
from app.models.user import User

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats")
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    total_docs = (await db.execute(select(func.count(Document.id)))).scalar()
    docs_by_status = (
        await db.execute(
            select(Document.status, func.count(Document.id)).group_by(Document.status)
        )
    ).all()
    docs_by_category = (
        await db.execute(
            select(Document.category, func.count(Document.id))
            .where(Document.category.is_not(None))
            .group_by(Document.category)
        )
    ).all()
    docs_by_priority = (
        await db.execute(
            select(Document.priority, func.count(Document.id))
            .where(Document.priority.is_not(None))
            .group_by(Document.priority)
        )
    ).all()

    total_workflows = (await db.execute(select(func.count(WorkflowRun.id)))).scalar()
    avg_confidence = (
        await db.execute(
            select(func.avg(Document.ai_confidence)).where(Document.ai_confidence.is_not(None))
        )
    ).scalar()

    return {
        "total_documents": total_docs,
        "total_workflows": total_workflows,
        "average_confidence": round(float(avg_confidence or 0), 3),
        "by_status": {row[0]: row[1] for row in docs_by_status},
        "by_category": {row[0]: row[1] for row in docs_by_category},
        "by_priority": {row[0]: row[1] for row in docs_by_priority},
    }
