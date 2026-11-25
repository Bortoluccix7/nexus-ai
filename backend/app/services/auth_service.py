from sqlalchemy.orm import Session

from app.models import User, Company, CompanyUser
from app.core.security import hash_password, verify_password
from app.schemas.auth import RegisterRequest


def register_user(
    db: Session,
    data: RegisterRequest
):
    # 1. Verificar se o e-mail já está cadastrado
    existing_user = db.query(User).filter(
        User.email == data.email
    ).first()

    if existing_user:
        return None

    # 2. Criar a empresa
    company = Company(
        name=data.company_name
    )

    # 3. Proteger a senha
    user = User(
        name=data.name,
        email=data.email,
        password_hash=hash_password(data.password)
    )

    try:
        # 4. Salvar empresa para obter seu ID
        db.add(company)
        db.flush()

        # 5. Salvar usuário para obter seu ID
        db.add(user)
        db.flush()

        # 6. Criar vínculo de proprietário
        membership = CompanyUser(
            company_id=company.id,
            user_id=user.id,
            role="owner"
        )

        db.add(membership)

        # 7. Confirmar todas as operações
        db.commit()

        db.refresh(user)

        return user

    except Exception:
        db.rollback()
        raise

def authenticate_user(
    db: Session,
    email: str,
    password: str
):
    # 1. Buscar usuário pelo e-mail
    user = db.query(User).filter(
        User.email == email
    ).first()

    # 2. Verificar se o usuário existe e está ativo
    if not user or not user.is_active:
        return None

    # 3. Verificar se a senha corresponde ao hash
    if not verify_password(password, user.password_hash):
        return None

    # 4. Credenciais válidas
    return user