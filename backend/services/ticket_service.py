from datetime import datetime, timezone

from sqlalchemy.orm import Session

from backend.models.ticket import Ticket, TicketStatus, TicketPriority
from backend.schemas.ticket import TicketCreate, TicketUpdate


def get_ticket_by_id(db: Session, ticket_id: int) -> Ticket | None:
    """Retourne un ticket par son ID, ou None."""
    return db.query(Ticket).filter(Ticket.id == ticket_id).first()


def get_tickets_for_user(db: Session, user_id: int, skip: int = 0, limit: int = 50) -> list[Ticket]:
    """Retourne les tickets créés par un utilisateur donné."""
    return (
        db.query(Ticket)
        .filter(Ticket.created_by_id == user_id)
        .order_by(Ticket.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_all_tickets(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    status: TicketStatus | None = None,
    priority: TicketPriority | None = None,
) -> list[Ticket]:
    """Retourne tous les tickets avec filtres optionnels (admin)."""
    query = db.query(Ticket)
    if status:
        query = query.filter(Ticket.status == status)
    if priority:
        query = query.filter(Ticket.priority == priority)
    return query.order_by(Ticket.created_at.desc()).offset(skip).limit(limit).all()


def create_ticket(db: Session, data: TicketCreate, user_id: int) -> Ticket:
    """Crée un nouveau ticket pour l'utilisateur donné."""
    ticket = Ticket(
        title=data.title,
        description=data.description,
        priority=data.priority,
        category=data.category,
        created_by_id=user_id,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


def update_ticket(db: Session, ticket: Ticket, data: TicketUpdate) -> Ticket:
    """Applique une mise à jour partielle sur un ticket existant."""
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(ticket, field, value)
    ticket.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.commit()
    db.refresh(ticket)
    return ticket


def delete_ticket(db: Session, ticket: Ticket) -> None:
    """Supprime définitivement un ticket."""
    db.delete(ticket)
    db.commit()


def count_by_status(db: Session) -> dict:
    """Retourne le nombre de tickets par statut (pour le dashboard)."""
    result = {}
    for s in TicketStatus:
        result[s.value] = db.query(Ticket).filter(Ticket.status == s).count()
    return result
