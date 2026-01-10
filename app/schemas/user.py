from pydantic import BaseModel, Field
from typing import Optional

from pydantic import EmailStr

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    version: int

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    version: int

    class Config:
        from_attributes = True
