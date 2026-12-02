from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime


# Dados recebidos na criação do assistente
class AssistantCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    personality: str = Field(default="professional", max_length=100)
    instructions: str | None = None


# Dados permitidos na atualização
class AssistantUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    personality: str | None = Field(default=None, max_length=100)
    instructions: str | None = None
    is_active: bool | None = None
# Dados públicos retornados pela API


class AssistantResponse(BaseModel):
    id: UUID
    company_id: UUID
    name: str
    personality: str
    instructions: str | None
    is_active: bool
    created_at: datetime

    model_config = {
        "from_attributes": True
    }
