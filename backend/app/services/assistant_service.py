from uuid import UUID

from sqlalchemy.orm import Session

from app.models.assistant import Assistant
from app.schemas.assistant import AssistantCreate, AssistantUpdate


def create_assistant(
    db: Session,
    company_id: UUID,
    data: AssistantCreate
) -> Assistant:
    assistant = Assistant(
        company_id=company_id,
        name=data.name,
        personality=data.personality,
        instructions=data.instructions
    )

    db.add(assistant)
    db.commit()
    db.refresh(assistant)

    return assistant


def get_company_assistants(
    db: Session,
    company_id: UUID
) -> list[Assistant]:
    assistants = (
        db.query(Assistant)
        .filter(
            Assistant.company_id == company_id,
            Assistant.is_active == True
        )
        .all()
    )

    return assistants


def get_assistant_by_id(
    db: Session,
    company_id: UUID,
    assistant_id: UUID
) -> Assistant | None:
    assistant = (
        db.query(Assistant)
        .filter(
            Assistant.id == assistant_id,
            Assistant.company_id == company_id
        )
        .first()
    )

    return assistant


def update_assistant(
    db: Session,
    assistant: Assistant,
    data: AssistantUpdate
) -> Assistant:
    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(assistant, field, value)

    db.commit()
    db.refresh(assistant)

    return assistant


def deactivate_assistant(
    db: Session,
    assistant: Assistant
) -> Assistant:
    assistant.is_active = False

    db.commit()
    db.refresh(assistant)

    return assistant
