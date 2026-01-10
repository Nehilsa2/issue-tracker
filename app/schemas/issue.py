from pydantic import BaseModel, Field
from typing import Optional, List
from app.schemas.label import Label
from datetime import datetime
from typing import List

class IssueBase(BaseModel):
    title: str = Field(..., min_length=1)
    description: Optional[str] = None
    assignee_id: Optional[int] = None

class IssueCreate(IssueBase):
    pass

class IssueUpdate(BaseModel):
    title: Optional[str] = None 
    description: Optional[str] = None 
    status: Optional[str] = None 
    assignee_id: Optional[int] = None 
    labels: Optional[List[str]] = None
    version: int  # 🔑 required for optimistic locking


class IssueResponse(IssueBase):
    id: int
    status: str
    version: int
    created_at: datetime
    resolved_at: Optional[datetime] = None
    labels: List[Label] = []

    class Config:
        from_attributes = True


class BulkStatusUpdate(BaseModel):
    issue_ids: List[int]
    status: str | None = None
    labels: List[str] | None = None
