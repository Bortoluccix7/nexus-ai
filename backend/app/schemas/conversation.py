
from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ConversationResponse(BaseModel):
    id: UUID
    company_id: UUID
    assistant_id: UUID
    customer_identifier: str
    customer_name: str | None
    channel: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    sender_type: str
    content: str
    external_message_id: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
