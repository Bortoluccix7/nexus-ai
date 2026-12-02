
from openai import OpenAI

from app.core.config import settings
from app.models.assistant import Assistant


def get_openai_client() -> OpenAI:
    if not settings.OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY não configurada.")

    return OpenAI(
        api_key=settings.OPENAI_API_KEY
    )


def generate_mock_response(
    assistant: Assistant,
    user_message: str
) -> str:

    message = user_message.lower()
    personality = (assistant.personality or "").lower()

    is_formal = any(
        word in personality
        for word in ["formal", "corporativo"]
    )

    if any(
        word in message
        for word in ["oi", "olá", "ola", "bom dia", "boa tarde", "boa noite"]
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

    if "nome" in message or "quem é você" in message:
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
    user_message: str
) -> str:

    if settings.USE_MOCK_AI:
        return generate_mock_response(
            assistant=assistant,
            user_message=user_message
        )

    client = get_openai_client()

    instructions = (
        f"Você é {assistant.name}. "
        f"Sua personalidade é {assistant.personality}. "
    )

    if assistant.instructions:
        instructions += assistant.instructions

    response = client.responses.create(
        model=settings.OPENAI_MODEL,
        instructions=instructions,
        input=user_message
    )

    return response.output_text
