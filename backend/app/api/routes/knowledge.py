
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import (
    get_current_company_membership,
    require_company_roles
)

from app.schemas.knowledge import (
    KnowledgeCreate,
    KnowledgeUpdate,
    KnowledgeResponse
)

from app.services import knowledge_service


router = APIRouter(
    prefix="/companies/{company_id}/knowledge",
    tags=["Knowledge"]
)


@router.post(
    "/",
    response_model=KnowledgeResponse,
    status_code=status.HTTP_201_CREATED
)
def create_knowledge(
    company_id: UUID,
    data: KnowledgeCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_company_roles("owner", "admin"))
):
    knowledge = knowledge_service.create_knowledge(
        db=db,
        company_id=company_id,
        title=data.title,
        category=data.category,
        content=data.content
    )

    return knowledge


@router.get(
    "/",
    response_model=list[KnowledgeResponse]
)
def list_knowledge(
    company_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(get_current_company_membership)
):
    knowledge = knowledge_service.get_company_knowledge(
        db=db,
        company_id=company_id
    )

    return knowledge


@router.get(
    "/{knowledge_id}",
    response_model=KnowledgeResponse
)
def get_knowledge(
    company_id: UUID,
    knowledge_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(get_current_company_membership)
):
    knowledge = knowledge_service.get_knowledge_by_id(
        db=db,
        company_id=company_id,
        knowledge_id=knowledge_id
    )

    if not knowledge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conhecimento não encontrado."
        )

    return knowledge


@router.put(
    "/{knowledge_id}",
    response_model=KnowledgeResponse
)
def update_knowledge(
    company_id: UUID,
    knowledge_id: UUID,
    data: KnowledgeUpdate,
    db: Session = Depends(get_db),
    membership=Depends(require_company_roles("owner", "admin"))
):
    knowledge = knowledge_service.get_knowledge_by_id(
        db=db,
        company_id=company_id,
        knowledge_id=knowledge_id
    )

    if not knowledge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conhecimento não encontrado."
        )

    updated_knowledge = knowledge_service.update_knowledge(
        db=db,
        knowledge=knowledge,
        title=data.title,
        category=data.category,
        content=data.content
    )

    return updated_knowledge


@router.delete(
    "/{knowledge_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_knowledge(
    company_id: UUID,
    knowledge_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_company_roles("owner", "admin"))
):
    knowledge = knowledge_service.get_knowledge_by_id(
        db=db,
        company_id=company_id,
        knowledge_id=knowledge_id
    )

    if not knowledge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conhecimento não encontrado."
        )

    knowledge_service.delete_knowledge(
        db=db,
        knowledge=knowledge
    )

    return None
