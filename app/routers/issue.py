from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.issue import Issue
from app.schemas.issue import IssueCreate, IssueUpdate, IssueResponse
from app.schemas.issue import BulkStatusUpdate
from app.models.issue_event import IssueEvent
from fastapi import UploadFile, File
import pandas as pd


router = APIRouter()


@router.post("/", response_model=IssueResponse)
def create_issue(payload: IssueCreate, db: Session = Depends(get_db)):
    issue = Issue(
        title=payload.title,
        description=payload.description,
        assignee_id=payload.assignee_id
    )
    db.add(issue)
    db.commit()
    db.refresh(issue)
    return issue


@router.get("/", response_model=list[IssueResponse])
def list_issues(
    status: str | None = Query(None),
    assignee_id: int | None = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Issue)

    if status:
        query = query.filter(Issue.status == status)
    if assignee_id:
        query = query.filter(Issue.assignee_id == assignee_id)

    return query.all()


@router.get("/{issue_id}", response_model=IssueResponse)
def get_issue(issue_id: int, db: Session = Depends(get_db)):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")
    return issue

@router.post("/import")
def import_issues(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    df = pd.read_csv(file.file)

    created = 0
    failed = 0
    errors = []

    for index, row in df.iterrows():
        try:
            if not row.get("title"):
                raise ValueError("Title is required")

            issue = Issue(
                title=row["title"],
                description=row.get("description"),
                status=row.get("status", "OPEN"),
                assignee_id=row.get("assignee_id")
            )
            db.add(issue)
            db.commit()
            created += 1

        except Exception as e:
            db.rollback()
            failed += 1
            errors.append({
                "row": index + 1,
                "error": str(e)
            })

    return {
        "created": created,
        "failed": failed,
        "errors": errors
    }


@router.patch("/{issue_id}", response_model=IssueResponse)
def update_issue(
    issue_id: int,
    payload: IssueUpdate,
    db: Session = Depends(get_db)
):
    issue = db.query(Issue).filter(Issue.id == issue_id).first()

    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    # 🔑 Optimistic concurrency check
    if payload.version != issue.version:
        raise HTTPException(
            status_code=409,
            detail="Version conflict. Issue was updated by another request."
        )

    for field, value in payload.model_dump(exclude={"version", "labels"}, exclude_unset=True).items():
        old = getattr(issue, field)
        if old != value:
            db.add(IssueEvent(
                issue_id=issue.id,
                field=field,
                old_value=str(old),
                new_value=str(value)
            ))
            setattr(issue, field, value)


    # Handle label updates with conflict/version check
    if payload.labels is not None:
        from app.models.label import Label
        current_labels = set(label.name for label in issue.labels)
        new_labels = set(payload.labels)
        if current_labels != new_labels:
            # Remove all labels first (atomic reset)
            issue.labels.clear()
            # Add or create new labels
            for label_name in new_labels:
                label = db.query(Label).filter(Label.name == label_name).first()
                if not label:
                    label = Label(name=label_name)
                    db.add(label)
                    db.flush()
                issue.labels.append(label)
            db.add(IssueEvent(
                issue_id=issue.id,
                field="labels",
                old_value=",".join(sorted(current_labels)),
                new_value=",".join(sorted(new_labels))
            ))

    issue.version += 1

    db.commit()
    db.refresh(issue)
    return issue

@router.post("/bulk-status")
def bulk_status_update(
    payload: BulkStatusUpdate,
    db: Session = Depends(get_db)
):
    issues = db.query(Issue).filter(Issue.id.in_(payload.issue_ids)).all()

    if len(issues) != len(payload.issue_ids):
        raise HTTPException(status_code=404, detail="One or more issues not found")

    # 🔑 STEP 1: VALIDATE FIRST (NO UPDATES YET)
    for issue in issues:
        if payload.status is not None and issue.status and issue.status.strip().upper() == "CLOSED":
            raise HTTPException(
                status_code=400,
                detail=f"Issue {issue.id} is already CLOSED"
            )

    # 🔑 STEP 2: APPLY UPDATES ONLY IF ALL ARE VALID
    try:
        from app.models.label import Label
        for issue in issues:
            # Update status if provided
            if payload.status is not None:
                issue.status = payload.status
            # Update labels if provided
            if payload.labels is not None:
                current_labels = set(label.name for label in issue.labels)
                new_labels = set(payload.labels)
                if current_labels != new_labels:
                    issue.labels.clear()
                    for label_name in new_labels:
                        label = db.query(Label).filter(Label.name == label_name).first()
                        if not label:
                            label = Label(name=label_name)
                            db.add(label)
                            db.flush()
                        issue.labels.append(label)
        db.commit()
        return {"message": "Bulk update successful"}

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Bulk update failed")


@router.get("/{issue_id}/timeline")
def issue_timeline(issue_id: int, db: Session = Depends(get_db)):
    events = (
        db.query(IssueEvent)
        .filter(IssueEvent.issue_id == issue_id)
        .order_by(IssueEvent.created_at)
        .all()
    )

    return [
        {
            "field": e.field,
            "old_value": e.old_value,
            "new_value": e.new_value,
            "timestamp": e.created_at
        }
        for e in events
    ]
