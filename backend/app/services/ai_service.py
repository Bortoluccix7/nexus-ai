
import re
import unicodedata

from openai import OpenAI

from app.core.config import settings
from app.models.assistant import Assistant
from app.models.message import Message
from app.models.knowledge import Knowledge


def get_openai_client() -> OpenAI:
    if not settings.OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY não configurada.")

    return OpenAI(
        api_key=settings.OPENAI_API_KEY
    )


def normalize_text(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.lower())
    value = "".join(
        char for char in value
        if not unicodedata.combining(char)
    )
    return re.sub(r"[^a-z0-9\s]", " ", value)


def generate_mock_response(
    assistant: Assistant,
    user_message: str,
    knowledge_items: list[Knowledge]
) -> str:

    message = normalize_text(user_message)
    personality = (assistant.personality or "").lower()

    is_formal = any(
        word in personality
        for word in ["formal", "corporativo"]
    )

    # Busca simples de conhecimento para os testes com Mock
    keyword_groups = {
        "horario": {
            "horario", "horarios", "hora", "horas",
            "abre", "abrem", "fecha", "fecham",
            "atendimento", "funcionamento"
        },
        "preco": {
            "preco", "precos", "valor", "valores",
            "custa", "custam"
        },
        "servico": {
            "servico", "servicos", "oferece",
            "oferecem", "fazem"
        }
    }

    message_words = set(message.split())

    for item in knowledge_items:
        entry_text = normalize_text(
            f"{item.title} {item.category}"
        )
        entry_words = set(entry_text.split())

        if message_words.intersection(entry_words):
            return item.content

        for keywords in keyword_groups.values():
            if (
                message_words.intersection(keywords)
                and entry_words.intersection(keywords)
            ):
                return item.content

    if any(
        word in message
        for word in ["oi", "ola", "bom dia", "boa tarde", "boa noite"]
    ):
        if is_formal:
            return (
                f"Olá! Sou {assistant.name}. "
                "Como posso ajudá-lo(a) hoje?"
            )

        return (
            f"Olá! Eu sou {assistant.name}. "
            "Como posso ajudar você hoje?"
        )

    if "nome" in message or "quem e voce" in message:
        return (
            f"Meu nome é {assistant.name}! "
            "Estou aqui para ajudar você."
        )

    if "ajuda" in message or "ajudar" in message:
        if is_formal:
            return (
                f"Certamente. Sou {assistant.name} e estou à disposição "
                "para auxiliá-lo(a). Como posso ajudar?"
            )

        return (
            f"Claro! Sou {assistant.name} e estou à disposição. "
            "Pode me contar o que você precisa!"
        )

    if is_formal:
        return (
            f"Compreendo sua solicitação. Sou {assistant.name} "
            "e estou à disposição para auxiliá-lo(a). "
            f"Recebi sua mensagem: '{user_message}'."
        )

    return (
        f"Entendi sua mensagem! Eu sou {assistant.name}. "
        f"Recebi: '{user_message}'. "
        "Como posso ajudar você com isso?"
    )


def generate_assistant_response(
    assistant: Assistant,
    user_message: str,
    conversation_history: list[Message],
    knowledge_items: list[Knowledge]
) -> str:

    if settings.USE_MOCK_AI:
        return generate_mock_response(
            assistant=assistant,
            user_message=user_message,
            knowledge_items=knowledge_items
        )

    client = get_openai_client()

    if knowledge_items:
        knowledge_context = "\n\n".join(
            (
                f"TÍTULO: {item.title}\n"
                f"CATEGORIA: {item.category}\n"
                f"INFORMAÇÃO: {item.content}"
            )
            for item in knowledge_items
        )
    else:
        knowledge_context = (
            "Nenhuma informação adicional foi cadastrada pela empresa."
        )

    instructions = f"""
IDENTIDADE:
Você é {assistant.name}, um assistente virtual de uma empresa.

PERSONALIDADE:
{assistant.personality or "Prestativo, educado e natural."}

INSTRUÇÕES DA EMPRESA:
{assistant.instructions or "Não existem instruções adicionais cadastradas."}

BASE DE CONHECIMENTO DA EMPRESA:
{knowledge_context}

REGRAS DE COMPORTAMENTO:
- Responda de maneira natural e coerente com sua personalidade.
- Siga as instruções específicas da empresa.
- Utilize a base de conhecimento para responder às perguntas dos clientes.
- Não invente preços, horários, serviços ou informações.
- Se a informação não estiver disponível, seja transparente.
- Considere o contexto das mensagens anteriores.
- Não invente informações sobre a empresa.
"""

    conversation_input = []

    for message in conversation_history:
        role = (
            "assistant"
            if message.sender_type == "assistant"
            else "user"
        )

        conversation_input.append({
            "role": role,
            "content": message.content
        })

    response = client.responses.create(
        model=settings.OPENAI_MODEL,
        instructions=instructions,
        input=conversation_input
    )

    return response.output_text
