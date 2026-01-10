from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.comment import Comment
from app.models.issue import Issue
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentResponse

router = APIRouter()


@router.post("/issues/{issue_id}/comments", response_model=CommentResponse)
def add_comment(
    issue_id: int,
    payload: CommentCreate,
    db: Session = Depends(get_db)
):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    author = db.query(User).filter(User.id == payload.author_id).first()
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")

    comment = Comment(
        body=payload.body,
        issue_id=issue_id,
        author_id=payload.author_id
    )

    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment
