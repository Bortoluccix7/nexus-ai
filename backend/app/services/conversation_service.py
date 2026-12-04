
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.assistant import Assistant
from app.models.conversation import Conversation


def get_open_conversation(
    db: Session,
    company_id: UUID,
    assistant_id: UUID,
    customer_identifier: str,
    channel: str = "whatsapp"
) -> Conversation | None:

    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.company_id == company_id,
            Conversation.assistant_id == assistant_id,
            Conversation.customer_identifier == customer_identifier,
            Conversation.channel == channel,
            Conversation.status == "open"
        )
        .first()
    )

    return conversation


def create_conversation(
    db: Session,
    company_id: UUID,
    assistant_id: UUID,
    customer_identifier: str,
    customer_name: str | None = None,
    channel: str = "whatsapp"
) -> Conversation:

    assistant = (
        db.query(Assistant)
        .filter(
            Assistant.id == assistant_id,
            Assistant.company_id == company_id,
            Assistant.is_active == True
        )
        .first()
    )

    if not assistant:
        raise ValueError(
            "Assistente não encontrado, inativo ou não pertence à empresa."
        )

    conversation = Conversation(
        company_id=company_id,
        assistant_id=assistant_id,
        customer_identifier=customer_identifier,
        customer_name=customer_name,
        channel=channel
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


def get_or_create_conversation(
    db: Session,
    company_id: UUID,
    assistant_id: UUID,
    customer_identifier: str,
    customer_name: str | None = None,
    channel: str = "whatsapp"
) -> Conversation:

    conversation = get_open_conversation(
        db=db,
        company_id=company_id,
        assistant_id=assistant_id,
        customer_identifier=customer_identifier,
        channel=channel
    )

    if conversation:
        return conversation

    return create_conversation(
        db=db,
        company_id=company_id,
        assistant_id=assistant_id,
        customer_identifier=customer_identifier,
        customer_name=customer_name,
        channel=channel
    )


def get_conversation_by_id(
    db: Session,
    company_id: UUID,
    conversation_id: UUID
) -> Conversation | None:

    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id,
            Conversation.company_id == company_id
        )
        .first()
    )

    return conversation


def get_company_conversations(
    db: Session,
    company_id: UUID
) -> list[Conversation]:

    return (
        db.query(Conversation)
        .filter(Conversation.company_id == company_id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )
