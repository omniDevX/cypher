from datetime import datetime
from pydantic import BaseModel, ConfigDict


class SavedQueryCreate(BaseModel):
    name: str
    cypher: str


class SavedQueryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    cypher: str
    created_at: datetime


class DeleteResult(BaseModel):
    deleted: bool