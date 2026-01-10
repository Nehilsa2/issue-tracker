from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserUpdate, UserResponse

router = APIRouter()

@router.patch("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, payload: UserUpdate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if payload.version != user.version:
        raise HTTPException(status_code=409, detail="Version conflict. User was updated by another request.")
    updates = payload.model_dump(exclude_unset=True, exclude={"version"})
    for field, value in updates.items():
        old = getattr(user, field)
        if old != value:
            setattr(user, field, value)
    user.version += 1
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        # Handle unique constraint violation for email
        if "unique constraint" in str(e).lower() or "duplicate key" in str(e).lower():
            raise HTTPException(status_code=400, detail="Email must be unique.")
        raise HTTPException(status_code=500, detail="Unexpected error: " + str(e))
    db.refresh(user)
    return user
