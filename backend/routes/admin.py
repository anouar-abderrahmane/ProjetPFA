from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.auth.dependencies import require_admin
from backend.database import get_db
from backend.models.audit_log import AuditLog
from backend.models.ticket import Ticket, TicketStatus
from backend.models.user import User

router = APIRouter(prefix="/admin", tags=["Administration"])


@router.get("/dashboard", summary="Statistiques globales du système")
def dashboard(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """
    Retourne les statistiques globales pour le tableau de bord administrateur :
    - Répartition des tickets par statut
    - Nombre d'utilisateurs actifs
    - 20 dernières actions du journal d'audit
    """
    ticket_stats = {}
    for s in TicketStatus:
        ticket_stats[s.value] = db.query(func.count(Ticket.id)).filter(Ticket.status == s).scalar()
    ticket_stats["total"] = db.query(func.count(Ticket.id)).scalar()

    user_stats = {
        "total": db.query(func.count(User.id)).scalar(),
        "active": db.query(func.count(User.id)).filter(User.is_active == True).scalar(),
    }

    recent_logs = (
        db.query(AuditLog)
        .order_by(AuditLog.timestamp.desc())
        .limit(20)
        .all()
    )

    return {
        "tickets": ticket_stats,
        "users": user_stats,
        "recent_activity": [
            {
                "id": log.id,
                "action": log.action,
                "user_id": log.user_id,
                "entity_type": log.entity_type,
                "entity_id": log.entity_id,
                "timestamp": log.timestamp.isoformat(),
            }
            for log in recent_logs
        ],
    }


@router.get("/audit-logs", summary="Journal d'audit complet")
def get_audit_logs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Retourne le journal d'audit paginé, du plus récent au plus ancien (admin)."""
    logs = (
        db.query(AuditLog)
        .order_by(AuditLog.timestamp.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [
        {
            "id": log.id,
            "action": log.action,
            "user_id": log.user_id,
            "entity_type": log.entity_type,
            "entity_id": log.entity_id,
            "details": log.details,
            "ip_address": log.ip_address,
            "timestamp": log.timestamp.isoformat(),
        }
        for log in logs
    ]
