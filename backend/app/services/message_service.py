
from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.message import Message
from app.models.conversation import Conversation


def create_message(
    db: Session,
    conversation_id: UUID,
    sender_type: str,
    content: str,
    external_message_id: str | None = None
) -> Message:

    message = Message(
        conversation_id=conversation_id,
        sender_type=sender_type,
        content=content,
        external_message_id=external_message_id
    )

    db.add(message)

    # Atualiza a data da última atividade da conversa.
    db.query(Conversation).filter(
        Conversation.id == conversation_id
    ).update(
        {
            Conversation.updated_at: func.now()
        },
        synchronize_session=False
    )

    db.commit()
    db.refresh(message)

    return message


def get_conversation_messages(
    db: Session,
    conversation_id: UUID
) -> list[Message]:

    messages = (
        db.query(Message)
        .filter(
            Message.conversation_id == conversation_id
        )
        .order_by(Message.created_at.asc())
        .all()
    )

    return messages


def get_message_by_external_id(
    db: Session,
    external_message_id: str
) -> Message | None:

    message = (
        db.query(Message)
        .filter(
            Message.external_message_id == external_message_id
        )
        .first()
    )

    return message
