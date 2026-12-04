
from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime


class KnowledgeCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    category: str = Field(min_length=2, max_length=50)
    content: str = Field(min_length=1)


class KnowledgeUpdate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    category: str = Field(min_length=2, max_length=50)
    content: str = Field(min_length=1)


class KnowledgeResponse(BaseModel):
    id: UUID
    company_id: UUID
    title: str
    category: str
    content: str
    created_at: datetime

    model_config = {
        "from_attributes": True
    }
