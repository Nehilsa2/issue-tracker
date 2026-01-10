from sqlalchemy import Column, Integer, ForeignKey, UniqueConstraint
from app.database import Base

class IssueLabel(Base):
    __tablename__ = "issue_labels"

    issue_id = Column(Integer, ForeignKey("issues.id"), primary_key=True)
    label_id = Column(Integer, ForeignKey("labels.id"), primary_key=True)

    __table_args__ = (
        UniqueConstraint("issue_id", "label_id", name="uix_issue_label"),
    )
