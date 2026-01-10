from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Issue(Base):
    __tablename__ = "issues"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    description = Column(String)
    status = Column(String, default="OPEN", index=True)

    assignee_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True)

    version = Column(Integer, default=1, nullable=False)  # 🔑 optimistic locking

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    assignee = relationship("User")
    comments = relationship("Comment", back_populates="issue", cascade="all, delete")
    labels = relationship(
        "Label",
        secondary="issue_labels",
        back_populates="issues"
    )
