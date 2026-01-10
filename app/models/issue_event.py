from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base

class IssueEvent(Base):
    __tablename__ = "issue_events"

    id = Column(Integer, primary_key=True)
    issue_id = Column(Integer, ForeignKey("issues.id", ondelete="CASCADE"), nullable=False, index=True)
    field = Column(String, nullable=False)
    old_value = Column(String)
    new_value = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
