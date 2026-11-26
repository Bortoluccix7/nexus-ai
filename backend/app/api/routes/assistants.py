from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import (
    get_current_company_membership,
    require_company_roles
)
from app.schemas.assistant import (
    AssistantCreate,
    AssistantUpdate,
    AssistantResponse
)
from app.services import assistant_service


router = APIRouter(
    prefix="/companies/{company_id}/assistants",
    tags=["Assistants"]
)


@router.post(
    "/",
    response_model=AssistantResponse,
    status_code=status.HTTP_201_CREATED
)
def create_assistant(
    company_id: UUID,
    data: AssistantCreate,
    db: Session = Depends(get_db),
    membership=Depends(require_company_roles("owner", "admin"))
):
    assistant = assistant_service.create_assistant(
        db=db,
        company_id=company_id,
        data=data
    )

    return assistant


@router.get(
    "/",
    response_model=list[AssistantResponse]
)
def list_assistants(
    company_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(get_current_company_membership)
):
    assistants = assistant_service.get_company_assistants(
        db=db,
        company_id=company_id
    )

    return assistants


@router.get(
    "/{assistant_id}",
    response_model=AssistantResponse
)
def get_assistant(
    company_id: UUID,
    assistant_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(get_current_company_membership)
):
    assistant = assistant_service.get_assistant_by_id(
        db=db,
        company_id=company_id,
        assistant_id=assistant_id
    )

    if not assistant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assistente não encontrado."
        )

    return assistant


@router.put(
    "/{assistant_id}",
    response_model=AssistantResponse
)
def update_assistant(
    company_id: UUID,
    assistant_id: UUID,
    data: AssistantUpdate,
    db: Session = Depends(get_db),
    membership=Depends(require_company_roles("owner", "admin"))
):
    assistant = assistant_service.get_assistant_by_id(
        db=db,
        company_id=company_id,
        assistant_id=assistant_id
    )

    if not assistant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assistente não encontrado."
        )

    updated_assistant = assistant_service.update_assistant(
        db=db,
        assistant=assistant,
        data=data
    )

    return updated_assistant


@router.delete(
    "/{assistant_id}",
    response_model=AssistantResponse
)
def delete_assistant(
    company_id: UUID,
    assistant_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(require_company_roles("owner", "admin"))
):
    assistant = assistant_service.get_assistant_by_id(
        db=db,
        company_id=company_id,
        assistant_id=assistant_id
    )

    if not assistant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assistente não encontrado."
        )

    deactivated_assistant = assistant_service.deactivate_assistant(
        db=db,
        assistant=assistant
    )

    return deactivated_assistant
