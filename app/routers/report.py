from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.issue import Issue
from app.models.user import User

router = APIRouter()


@router.get("/top-assignees")
def top_assignees(db: Session = Depends(get_db)):
    results = (
        db.query(
            User.id,
            User.name,
            func.count(Issue.id).label("issue_count")
        )
        .join(Issue, Issue.assignee_id == User.id)
        .group_by(User.id, User.name)
        .order_by(func.count(Issue.id).desc())
        .all()
    )

    return [
        {
            "user_id": r.id,
            "name": r.name,
            "issue_count": r.issue_count
        }
        for r in results
    ]


@router.get("/latency")
def average_resolution_time(db: Session = Depends(get_db)):
    avg_time = (
        db.query(
            func.avg(Issue.resolved_at - Issue.created_at)
        )
        .filter(Issue.resolved_at.isnot(None))
        .scalar()
    )

    return {
        "average_resolution_time": str(avg_time) if avg_time else None
    }
