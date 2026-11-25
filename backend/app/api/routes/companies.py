from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.dependencies import (
    get_current_company_membership
)
from app.core.database import get_db
from app.models import CompanyUser
from app.core.dependencies import require_company_roles

router = APIRouter()


@router.get("/{company_id}/membership")
def get_company_membership(
    membership: CompanyUser = Depends(
        get_current_company_membership
    )
):
    return {
        "company_id": str(membership.company_id),
        "user_id": str(membership.user_id),
        "role": membership.role,
        "message": "Acesso autorizado ao Nexus AI!"
    }


@router.get("/{company_id}/settings")
def get_company_settings(
    membership: CompanyUser = Depends(
        require_company_roles("owner", "admin")
    )
):
    return {
        "company_id": str(membership.company_id),
        "role": membership.role,
        "message": "Acesso autorizado às configurações!"
    }
