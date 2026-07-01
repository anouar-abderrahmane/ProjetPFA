from datetime import datetime, timedelta, timezone

import jwt
from jwt import PyJWTError
from fastapi import HTTPException, status

from backend.config import settings


def create_access_token(data: dict) -> str:
    """Crée un JWT signé HS256 avec une expiration configurée dans .env."""
    payload = data.copy()
    payload["exp"] = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def verify_token(token: str) -> dict:
    """
    Décode et valide un JWT.
    Lève HTTP 401 si le token est invalide, mal formé ou expiré.
    """
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        if payload.get("sub") is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token invalide : champ 'sub' manquant",
            )
        return payload
    except PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou expiré",
            headers={"WWW-Authenticate": "Bearer"},
        )
