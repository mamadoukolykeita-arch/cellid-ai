"""Sécurité : hachage des mots de passe, sessions, CSRF."""
import hashlib
import hmac
import os
import secrets

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db
from .models import Utilisateur

_SCRYPT_N = 2**14
_SCRYPT_R = 8
_SCRYPT_P = 1


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.scrypt(
        password.encode("utf-8"), salt=salt, n=_SCRYPT_N, r=_SCRYPT_R, p=_SCRYPT_P, dklen=32
    )
    return f"scrypt${_SCRYPT_N}${_SCRYPT_R}${_SCRYPT_P}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, n, r, p, salt_hex, digest_hex = stored.split("$")
        if algo != "scrypt":
            return False
        digest = hashlib.scrypt(
            password.encode("utf-8"),
            salt=bytes.fromhex(salt_hex),
            n=int(n),
            r=int(r),
            p=int(p),
            dklen=len(bytes.fromhex(digest_hex)),
        )
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError):
        return False


_DUMMY_HASH = hash_password(secrets.token_hex(16))


def authenticate(db: Session, email: str, password: str) -> Utilisateur | None:
    """Vérifie les identifiants en temps constant, même si l'e-mail est inconnu."""
    user = db.scalar(select(Utilisateur).where(Utilisateur.email == email))
    stored = user.mot_de_passe_hash if user is not None else _DUMMY_HASH
    valid = verify_password(password, stored)
    return user if valid and user is not None else None


def require_api_token(request: Request) -> None:
    """Protège l'API si API_TOKEN est configuré (sinon accès public de démonstration)."""
    if not settings.api_token:
        return
    expected = f"Bearer {settings.api_token}"
    provided = request.headers.get("authorization", "")
    if not hmac.compare_digest(provided, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Jeton API requis.",
            headers={"WWW-Authenticate": "Bearer"},
        )


def csrf_token(request: Request) -> str:
    token = request.session.get("csrf")
    if not token:
        token = secrets.token_urlsafe(32)
        request.session["csrf"] = token
    return token


def check_csrf(request: Request, submitted: str | None) -> None:
    expected = request.session.get("csrf")
    if not expected or not submitted or not hmac.compare_digest(expected, submitted):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Jeton CSRF invalide.")


def get_current_user(request: Request, db: Session = Depends(get_db)) -> Utilisateur | None:
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return db.get(Utilisateur, user_id)


def require_user(user: Utilisateur | None = Depends(get_current_user)) -> Utilisateur:
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_303_SEE_OTHER,
            headers={"Location": "/login?next=/dashboard"},
            detail="Authentification requise.",
        )
    return user
