from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.auth.jwt_handler import verify_token
from backend.models.user import User, UserRole

# HTTPBearer extrait le token depuis l'en-tête Authorization: Bearer <token>.
# auto_error=False : on gère nous-mêmes l'absence de token pour renvoyer un 401
# (sémantique HTTP correcte pour "non authentifié"), et non le 403 par défaut.
_bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Dépendance FastAPI : extrait l'utilisateur depuis le JWT.
    Utilisé sur toutes les routes protégées.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Non authentifié : token manquant",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = verify_token(credentials.credentials)

    try:
        user_id = int(payload["sub"])
    except (KeyError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide : identifiant utilisateur manquant",
        )

    user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Utilisateur introuvable ou compte désactivé",
        )
    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Dépendance FastAPI : vérifie que l'utilisateur est administrateur.
    Lève HTTP 403 si ce n'est pas le cas.
    """
    if current_user.role != UserRole.admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès réservé aux administrateurs",
        )
    return current_user
