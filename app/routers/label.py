from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.issue import Issue
from app.models.label import Label
from app.schemas.label import LabelUpdate

router = APIRouter()


@router.put("/issues/{issue_id}/labels")
def replace_labels(
    issue_id: int,
    payload: LabelUpdate,
    db: Session = Depends(get_db)
):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    try:
        # Clear existing labels
        issue.labels.clear()

        for label_name in payload.labels:
            label = db.query(Label).filter(Label.name == label_name).first()
            if not label:
                label = Label(name=label_name)
                db.add(label)
                db.flush()  # get label.id

            issue.labels.append(label)

        db.commit()
        return {"message": "Labels updated successfully"}

    except Exception:
        db.rollback()
        raise HTTPException(status_code=400, detail="Failed to update labels")


