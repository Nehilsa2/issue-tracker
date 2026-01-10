
from pydantic import BaseModel
from typing import List

class Label(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True

class LabelUpdate(BaseModel):
    labels: List[str]
