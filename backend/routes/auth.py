from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from backend.auth.dependencies import get_current_user
from backend.auth.jwt_handler import create_access_token
from backend.database import get_db
from backend.models.user import User
from backend.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from backend.schemas.user import UserRead
from backend.services import audit_service
from backend.services.user_service import authenticate_user, create_user, get_user_by_email

router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Inscription d'un nouvel utilisateur",
)
def register(data: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    """
    Crée un nouveau compte utilisateur.

    - L'email doit être unique dans le système.
    - Le mot de passe est hashé (bcrypt) avant stockage — jamais en clair.
    - Le rôle par défaut est `user` ; seul un admin peut accorder le rôle `admin`.
    """
    if get_user_by_email(db, data.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Un compte existe déjà avec cet email",
        )
    user = create_user(db, data)
    audit_service.log_action(
        db, "user_registered",
        user_id=user.id, entity_type="user", entity_id=user.id,
        details={"email": user.email},
        ip_address=request.client.host if request.client else None,
    )
    return user


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Connexion — obtenir un token JWT",
)
def login(data: LoginRequest, request: Request, db: Session = Depends(get_db)):
    """
    Authentifie un utilisateur et retourne un token JWT Bearer.

    - Le token contient l'ID et le rôle de l'utilisateur.
    - Durée de validité configurable via ACCESS_TOKEN_EXPIRE_MINUTES dans .env.
    - Le message d'erreur est volontairement générique (protection anti-énumération).
    """
    user = authenticate_user(db, data.email, data.password)
    if not user:
        audit_service.log_action(
            db, "user_login_failed",
            details={"email": data.email},
            ip_address=request.client.host if request.client else None,
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token({"sub": str(user.id), "role": user.role})
    audit_service.log_action(
        db, "user_login",
        user_id=user.id, entity_type="user", entity_id=user.id,
        ip_address=request.client.host if request.client else None,
    )
    return TokenResponse(access_token=token)


@router.get(
    "/me",
    response_model=UserRead,
    summary="Profil de l'utilisateur connecté",
)
def get_me(current_user: User = Depends(get_current_user)):
    """
    Retourne le profil complet de l'utilisateur authentifié.
    Nécessite un token JWT valide dans l'en-tête Authorization: Bearer <token>.
    """
    return current_user
