
from uuid import UUID

import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models import User, CompanyUser


# Esquema de autenticação Bearer
oauth2_scheme = HTTPBearer()


# Obter o usuário autenticado
def get_current_user(
    credentials=Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    try:
        # 1. Validar e decodificar o token
        token = credentials.credentials
        payload = decode_access_token(token)

        # 2. Recuperar o identificador do usuário
        subject = payload.get("sub")

        if not subject:
            raise ValueError("Token sem identificador.")

        user_id = UUID(subject)

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # 3. Buscar o usuário no banco
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    # 4. Verificar se o usuário existe e está ativo
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário não autenticado.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user

# Verificar acesso do usuário a uma empresa


def get_current_company_membership(
    company_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Buscar vínculo entre usuário e empresa
    membership = db.query(CompanyUser).filter(
        CompanyUser.company_id == company_id,
        CompanyUser.user_id == current_user.id
    ).first()

    # Bloquear acesso caso não exista vínculo
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Você não tem acesso a esta empresa."
        )

    return membership

# Verificar permissões por função dentro da empresa


def require_company_roles(*allowed_roles: str):

    def role_checker(
        membership: CompanyUser = Depends(
            get_current_company_membership
        )
    ):
        if membership.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Você não tem permissão para realizar esta ação."
            )

        return membership

    return role_checker
