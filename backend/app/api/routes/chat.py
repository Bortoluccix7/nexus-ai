
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from openai import APIError, RateLimitError

from app.core.database import get_db
from app.core.dependencies import get_current_company_membership

from app.schemas.chat import ChatRequest, ChatResponse

from app.services import (
    assistant_service,
    conversation_service,
    message_service,
    knowledge_service
)

from app.services.ai_service import generate_assistant_response


router = APIRouter(
    prefix="/companies/{company_id}/assistants/{assistant_id}/chat",
    tags=["Chat"]
)


@router.post(
    "/",
    response_model=ChatResponse
)
def chat_with_assistant(
    company_id: UUID,
    assistant_id: UUID,
    data: ChatRequest,
    db: Session = Depends(get_db),
    membership=Depends(get_current_company_membership)
):
    # 1. Buscar o assistente da empresa
    assistant = assistant_service.get_assistant_by_id(
        db=db,
        company_id=company_id,
        assistant_id=assistant_id
    )

    if not assistant or not assistant.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assistente não encontrado ou inativo."
        )

    # 2. Encontrar ou criar a conversa
    conversation = conversation_service.get_or_create_conversation(
        db=db,
        company_id=company_id,
        assistant_id=assistant_id,
        customer_identifier=data.customer_identifier,
        customer_name=data.customer_name,
        channel="whatsapp"
    )

    # 3. Salvar a mensagem recebida
    message_service.create_message(
        db=db,
        conversation_id=conversation.id,
        sender_type="customer",
        content=data.message
    )

    # 4. Buscar histórico da conversa
    conversation_history = message_service.get_conversation_messages(
        db=db,
        conversation_id=conversation.id
    )

    # 5. Buscar conhecimentos cadastrados pela empresa
    knowledge_items = knowledge_service.get_company_knowledge(
        db=db,
        company_id=company_id
    )

    # 6. Gerar resposta do assistente
    try:
        answer = generate_assistant_response(
            assistant=assistant,
            user_message=data.message,
            conversation_history=conversation_history,
            knowledge_items=knowledge_items
        )

    except RateLimitError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Serviço de IA temporariamente indisponível. Tente novamente mais tarde."
        )

    except APIError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Não foi possível obter uma resposta da inteligência artificial."
        )

    # 7. Salvar a resposta do assistente
    message_service.create_message(
        db=db,
        conversation_id=conversation.id,
        sender_type="assistant",
        content=answer
    )

    # 8. Retornar a resposta
    return ChatResponse(
        assistant_id=assistant.id,
        conversation_id=conversation.id,
        message=answer
    )
