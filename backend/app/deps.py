import uuid

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .database import get_db
from .models import Ops, Warga
from .security import decode_token

bearer = HTTPBearer(auto_error=False)


def _payload_or_401(credentials: HTTPAuthorizationCredentials | None) -> dict:
    if credentials is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Belum login")
    payload = decode_token(credentials.credentials)
    if payload is None or payload.get("type") != "access":
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token tidak valid atau kadaluarsa")
    return payload


def get_current_warga(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> Warga:
    payload = _payload_or_401(credentials)
    if payload.get("role") != "warga":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Hanya untuk akun warga")
    warga = db.get(Warga, uuid.UUID(payload["sub"]))
    if warga is None or not warga.email_verified:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Akun tidak ditemukan")
    return warga


def get_current_ops(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> Ops:
    payload = _payload_or_401(credentials)
    if payload.get("role") != "ops":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Hanya untuk akun ops")
    ops = db.get(Ops, uuid.UUID(payload["sub"]))
    if ops is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Akun tidak ditemukan")
    return ops
