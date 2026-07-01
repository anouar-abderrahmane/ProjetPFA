from datetime import datetime

from pydantic import BaseModel, EmailStr

from backend.models.user import UserRole


class UserRead(BaseModel):
    """Schéma de sortie — ne contient jamais le mot de passe."""
    id: int
    email: EmailStr
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str


class UserUpdate(BaseModel):
    """Tous les champs sont optionnels pour un PATCH partiel."""
    full_name: str | None = None
    is_active: bool | None = None
    role: UserRole | None = None
