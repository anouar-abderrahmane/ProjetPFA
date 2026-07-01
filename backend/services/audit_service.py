import json

from sqlalchemy.orm import Session

from backend.models.audit_log import AuditLog


def log_action(
    db: Session,
    action: str,
    user_id: int | None = None,
    entity_type: str | None = None,
    entity_id: int | None = None,
    details: dict | None = None,
    ip_address: str | None = None,
) -> AuditLog:
    """
    Enregistre une action dans le journal d'audit.

    Args:
        db:          Session SQLAlchemy active.
        action:      Code de l'action (ex: 'ticket_created', 'user_login').
        user_id:     ID de l'utilisateur à l'origine de l'action.
        entity_type: Type de ressource concernée ('ticket', 'user', 'auth').
        entity_id:   ID de la ressource concernée.
        details:     Contexte supplémentaire (avant/après, données modifiées).
        ip_address:  Adresse IP de la requête.
    """
    entry = AuditLog(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details=json.dumps(details, ensure_ascii=False, default=str) if details else None,
        ip_address=ip_address,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
