from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from backend.auth.dependencies import get_current_user, require_admin
from backend.database import get_db
from backend.models.user import User, UserRole
from backend.schemas.user import UserRead, UserUpdate
from backend.services import audit_service, user_service

router = APIRouter(prefix="/users", tags=["Utilisateurs"])


@router.get("/", response_model=list[UserRead], summary="Lister tous les utilisateurs")
def list_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """Retourne la liste paginée de tous les utilisateurs (admin uniquement)."""
    return user_service.get_all_users(db, skip, limit)


@router.get("/{user_id}", response_model=UserRead, summary="Profil d'un utilisateur")
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retourne le profil d'un utilisateur. Un user ne peut voir que le sien."""
    if current_user.role != UserRole.admin and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Accès refusé")
    user = user_service.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")
    return user


@router.patch("/{user_id}", response_model=UserRead, summary="Modifier un utilisateur")
def update_user(
    user_id: int,
    data: UserUpdate,
    request: Request,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Modifie un utilisateur (admin uniquement). Permet de changer le rôle et le statut."""
    user = user_service.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")
    user = user_service.update_user(db, user, data)
    audit_service.log_action(
        db, "user_updated",
        user_id=admin.id, entity_type="user", entity_id=user_id,
        details=data.model_dump(exclude_unset=True),
        ip_address=request.client.host if request.client else None,
    )
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="Désactiver un compte")
def deactivate_user(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """Désactive un compte utilisateur (soft delete). Admin uniquement."""
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Impossible de désactiver son propre compte")
    user = user_service.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")
    user_service.delete_user(db, user)
    audit_service.log_action(
        db, "user_deactivated",
        user_id=admin.id, entity_type="user", entity_id=user_id,
        ip_address=request.client.host if request.client else None,
    )
