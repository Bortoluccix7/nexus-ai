
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_company_membership

from app.schemas.conversation import (
    ConversationResponse,
    MessageResponse
)

from app.services import conversation_service
from app.services import message_service


router = APIRouter()


@router.get(
    "/companies/{company_id}/conversations",
    response_model=list[ConversationResponse]
)
def list_conversations(
    company_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(get_current_company_membership)
):
    conversations = conversation_service.get_company_conversations(
        db=db,
        company_id=company_id
    )

    return conversations


@router.get(
    "/companies/{company_id}/conversations/{conversation_id}/messages",
    response_model=list[MessageResponse]
)
def list_conversation_messages(
    company_id: UUID,
    conversation_id: UUID,
    db: Session = Depends(get_db),
    membership=Depends(get_current_company_membership)
):
    conversation = conversation_service.get_conversation_by_id(
        db=db,
        company_id=company_id,
        conversation_id=conversation_id
    )

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversa não encontrada."
        )

    messages = message_service.get_conversation_messages(
        db=db,
        conversation_id=conversation_id
    )

    return messages
