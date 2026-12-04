
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.knowledge import Knowledge


def create_knowledge(
    db: Session,
    company_id: UUID,
    title: str,
    category: str,
    content: str
) -> Knowledge:

    knowledge = Knowledge(
        company_id=company_id,
        title=title,
        category=category,
        content=content
    )

    db.add(knowledge)
    db.commit()
    db.refresh(knowledge)

    return knowledge


def get_company_knowledge(
    db: Session,
    company_id: UUID
) -> list[Knowledge]:

    return (
        db.query(Knowledge)
        .filter(Knowledge.company_id == company_id)
        .order_by(Knowledge.created_at.desc())
        .all()
    )


def get_knowledge_by_id(
    db: Session,
    company_id: UUID,
    knowledge_id: UUID
) -> Knowledge | None:

    return (
        db.query(Knowledge)
        .filter(
            Knowledge.id == knowledge_id,
            Knowledge.company_id == company_id
        )
        .first()
    )


def update_knowledge(
    db: Session,
    knowledge: Knowledge,
    title: str,
    category: str,
    content: str
) -> Knowledge:

    knowledge.title = title
    knowledge.category = category
    knowledge.content = content

    db.commit()
    db.refresh(knowledge)

    return knowledge


def delete_knowledge(
    db: Session,
    knowledge: Knowledge
) -> None:

    db.delete(knowledge)
    db.commit()
