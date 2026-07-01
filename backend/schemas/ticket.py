from datetime import datetime

from pydantic import BaseModel, field_validator

from backend.models.ticket import TicketStatus, TicketPriority


class TicketCreate(BaseModel):
    title: str
    description: str
    priority: TicketPriority = TicketPriority.medium
    category: str | None = None

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Le titre ne peut pas être vide")
        if len(v) > 255:
            raise ValueError("Le titre ne doit pas dépasser 255 caractères")
        return v

    @field_validator("description")
    @classmethod
    def description_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("La description ne peut pas être vide")
        return v.strip()


class TicketUpdate(BaseModel):
    """Modification partielle d'un ticket (admin uniquement pour status/assigned_to)."""
    title: str | None = None
    description: str | None = None
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    category: str | None = None
    assigned_to_id: int | None = None


class TicketRead(BaseModel):
    id: int
    title: str
    description: str
    status: TicketStatus
    priority: TicketPriority
    category: str | None
    created_by_id: int
    assigned_to_id: int | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
