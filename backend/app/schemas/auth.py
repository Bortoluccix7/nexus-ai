from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, ConfigDict


# Dados recebidos no cadastro
class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8)
    company_name: str = Field(min_length=2, max_length=150)


# Dados públicos do usuário
class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: EmailStr

# Dados recebidos no login
class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)

# Resposta do login
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"