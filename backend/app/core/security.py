from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.core.config import settings


# Configuração do algoritmo de hash de senhas
password_hash = PasswordHash.recommended()


# Criar hash de uma senha
def hash_password(password: str) -> str:
    return password_hash.hash(password)


# Verificar uma senha
def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    return password_hash.verify(
        plain_password,
        hashed_password
    )


# Criar token JWT
def create_access_token(
    subject: str,
    expires_delta: timedelta | None = None
) -> str:

    if not settings.JWT_SECRET_KEY:
        raise RuntimeError("JWT_SECRET_KEY não configurada.")

    now = datetime.now(timezone.utc)

    expire = now + (
        expires_delta or timedelta(minutes=30)
    )

    payload = {
        "sub": subject,
        "iat": now,
        "exp": expire
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm="HS256"
    )


# Validar token JWT
def decode_access_token(token: str) -> dict:

    if not settings.JWT_SECRET_KEY:
        raise RuntimeError("JWT_SECRET_KEY não configurada.")

    return jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=["HS256"]
    )