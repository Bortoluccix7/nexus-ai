
from pydantic import BaseModel, Field
from uuid import UUID


class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=4000
    )

    customer_identifier: str = Field(
        min_length=1,
        max_length=100
    )

    customer_name: str | None = Field(
        default=None,
        max_length=150
    )


class ChatResponse(BaseModel):
    assistant_id: UUID
    conversation_id: UUID
    message: str
