from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from backend.auth.dependencies import get_current_user, require_admin
from backend.database import get_db
from backend.models.ticket import TicketStatus, TicketPriority
from backend.models.user import User, UserRole
from backend.schemas.ticket import TicketCreate, TicketRead, TicketUpdate
from backend.services import audit_service, ticket_service

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.get("/", response_model=list[TicketRead], summary="Lister les tickets")
def list_tickets(
    skip: int = 0,
    limit: int = 50,
    status: TicketStatus | None = None,
    priority: TicketPriority | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    - **Admin** : retourne tous les tickets avec filtres optionnels.
    - **User** : retourne uniquement ses propres tickets.
    """
    if current_user.role == UserRole.admin:
        return ticket_service.get_all_tickets(db, skip, limit, status, priority)
    return ticket_service.get_tickets_for_user(db, current_user.id, skip, limit)


@router.post("/", response_model=TicketRead, status_code=status.HTTP_201_CREATED,
             summary="Créer un ticket")
def create_ticket(
    data: TicketCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Crée un nouveau ticket associé à l'utilisateur connecté."""
    ticket = ticket_service.create_ticket(db, data, current_user.id)
    audit_service.log_action(
        db, "ticket_created",
        user_id=current_user.id, entity_type="ticket", entity_id=ticket.id,
        details={"title": ticket.title, "priority": ticket.priority},
        ip_address=request.client.host if request.client else None,
    )
    return ticket


@router.get("/{ticket_id}", response_model=TicketRead, summary="Détail d'un ticket")
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retourne un ticket. Un utilisateur ne peut voir que ses propres tickets."""
    ticket = ticket_service.get_ticket_by_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket introuvable")
    if current_user.role != UserRole.admin and ticket.created_by_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return ticket


@router.patch("/{ticket_id}", response_model=TicketRead, summary="Modifier un ticket")
def update_ticket(
    ticket_id: int,
    data: TicketUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Modification partielle d'un ticket.
    - **User** : peut modifier titre/description/priorité/catégorie de ses tickets.
    - **Admin** : peut tout modifier (statut, assignation inclus).
    """
    ticket = ticket_service.get_ticket_by_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket introuvable")

    if current_user.role != UserRole.admin:
        if ticket.created_by_id != current_user.id:
            raise HTTPException(status_code=403, detail="Accès refusé")
        # Reconstruire le payload en excluant les champs réservés aux admins,
        # plutôt que de les passer à None (ce qui violerait les contraintes NOT NULL).
        allowed = {k: v for k, v in data.model_dump(exclude_unset=True).items()
                   if k not in {"status", "assigned_to_id"}}
        data = TicketUpdate(**allowed)

    old_status = ticket.status
    applied = data.model_dump(exclude_unset=True, exclude_none=True)
    ticket = ticket_service.update_ticket(db, ticket, data)

    action = "ticket_status_changed" if data.status and data.status != old_status else "ticket_updated"
    audit_service.log_action(
        db, action,
        user_id=current_user.id, entity_type="ticket", entity_id=ticket.id,
        details=applied, ip_address=request.client.host if request.client else None,
    )
    return ticket


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="Supprimer un ticket")
def delete_ticket(
    ticket_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Supprime un ticket. Admin peut tout supprimer ; user seulement les siens."""
    ticket = ticket_service.get_ticket_by_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket introuvable")
    if current_user.role != UserRole.admin and ticket.created_by_id != current_user.id:
        raise HTTPException(status_code=403, detail="Accès refusé")

    audit_service.log_action(
        db, "ticket_deleted",
        user_id=current_user.id, entity_type="ticket", entity_id=ticket_id,
        details={"title": ticket.title}, ip_address=request.client.host if request.client else None,
    )
    ticket_service.delete_ticket(db, ticket)
