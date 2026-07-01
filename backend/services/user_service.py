from sqlalchemy.orm import Session

from backend.auth.password import hash_password, verify_password
from backend.models.user import User, UserRole
from backend.schemas.auth import RegisterRequest
from backend.schemas.user import UserUpdate


def get_user_by_email(db: Session, email: str) -> User | None:
    """Retourne un utilisateur par son email (insensible à la casse)."""
    return db.query(User).filter(User.email == email.lower()).first()


def get_user_by_id(db: Session, user_id: int) -> User | None:
    """Retourne un utilisateur par son ID, ou None."""
    return db.query(User).filter(User.id == user_id).first()


def get_all_users(db: Session, skip: int = 0, limit: int = 100) -> list[User]:
    """Retourne la liste paginée de tous les utilisateurs (admin)."""
    return db.query(User).offset(skip).limit(limit).all()


def create_user(db: Session, data: RegisterRequest) -> User:
    """Crée un nouvel utilisateur avec mot de passe hashé."""
    user = User(
        email=data.email.lower(),
        full_name=data.full_name,
        hashed_password=hash_password(data.password),
        role=UserRole.user,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    """
    Vérifie les identifiants de connexion.
    Retourne l'utilisateur si valide, None sinon.
    Ne distingue pas intentionnellement 'email inconnu' et 'mauvais mot de passe'
    (protection contre l'énumération d'emails).
    """
    user = get_user_by_email(db, email)
    if not user or not user.is_active:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def update_user(db: Session, user: User, data: UserUpdate) -> User:
    """Applique une mise à jour partielle sur un utilisateur existant."""
    if data.full_name is not None:
        user.full_name = data.full_name
    if data.is_active is not None:
        user.is_active = data.is_active
    if data.role is not None:
        user.role = data.role
    db.commit()
    db.refresh(user)
    return user


def delete_user(db: Session, user: User) -> None:
    """Désactive un compte (soft delete) plutôt que de le supprimer."""
    user.is_active = False
    db.commit()
