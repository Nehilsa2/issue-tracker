from sqlalchemy import Column, Integer, ForeignKey, UniqueConstraint
from app.database import Base

class IssueLabel(Base):
    __tablename__ = "issue_labels"

    issue_id = Column(Integer, ForeignKey("issues.id", ondelete="CASCADE"), primary_key=True, index=True)
    label_id = Column(Integer, ForeignKey("labels.id", ondelete="CASCADE"), primary_key=True, index=True)

    __table_args__ = (
        UniqueConstraint("issue_id", "label_id", name="uix_issue_label"),
    )
