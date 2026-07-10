import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Ops, Warga
from ..otp import check_resend_cooldown, create_and_send_otp, validate_otp
from ..ratelimit import rate_limit_auth
from ..schemas import (
    EmailRequest,
    LoginRequest,
    MessageResponse,
    OpsLoginRequest,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
    VerifyOtpRequest,
)
from ..security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"], dependencies=[Depends(rate_limit_auth)])


def _tokens(subject_id, role: str, nama: str) -> TokenResponse:
    return TokenResponse(
        access_token=create_access_token(subject_id, role),
        refresh_token=create_refresh_token(subject_id, role),
        role=role,
        nama=nama,
    )


@router.post("/register", response_model=MessageResponse)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    warga = db.query(Warga).filter(Warga.email == body.email).first()
    if warga is not None and warga.email_verified:
        raise HTTPException(400, "Email sudah terdaftar. Silakan login.")

    if warga is None:
        warga = Warga(email=body.email)
        db.add(warga)

    # Registrasi ulang sebelum verifikasi -> timpa data lama
    warga.nama = body.nama
    warga.no_hp = body.no_hp
    warga.alamat = body.alamat
    warga.password_hash = hash_password(body.password)
    db.flush()

    create_and_send_otp(db, warga, "register")
    db.commit()
    return MessageResponse(message="Kode OTP sudah dikirim ke email kamu.")


@router.post("/verify-otp", response_model=TokenResponse)
def verify_otp(body: VerifyOtpRequest, db: Session = Depends(get_db)):
    warga = db.query(Warga).filter(Warga.email == body.email).first()
    if warga is None:
        raise HTTPException(404, "Email tidak terdaftar")
    if warga.email_verified:
        raise HTTPException(400, "Akun sudah terverifikasi. Silakan login.")

    validate_otp(db, warga, body.kode_otp, "register")
    warga.email_verified = True
    db.commit()
    return _tokens(warga.id, "warga", warga.nama)


@router.post("/resend-otp", response_model=MessageResponse)
def resend_otp(body: EmailRequest, db: Session = Depends(get_db)):
    warga = db.query(Warga).filter(Warga.email == body.email).first()
    if warga is None:
        raise HTTPException(404, "Email tidak terdaftar")
    if warga.email_verified:
        raise HTTPException(400, "Akun sudah terverifikasi. Silakan login.")

    check_resend_cooldown(db, warga, "register")
    create_and_send_otp(db, warga, "register")
    db.commit()
    return MessageResponse(message="Kode OTP baru sudah dikirim.")


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    warga = db.query(Warga).filter(Warga.email == body.email).first()
    if warga is None or not verify_password(body.password, warga.password_hash):
        raise HTTPException(401, "Email atau password salah")
    if not warga.email_verified:
        raise HTTPException(403, "Email belum diverifikasi. Silakan verifikasi OTP dulu.")
    return _tokens(warga.id, "warga", warga.nama)


@router.post("/ops/login", response_model=TokenResponse)
def ops_login(body: OpsLoginRequest, db: Session = Depends(get_db)):
    ops = db.query(Ops).filter(Ops.username == body.username).first()
    if ops is None or not verify_password(body.password, ops.password_hash):
        raise HTTPException(401, "Username atau password salah")
    return _tokens(ops.id, "ops", ops.nama)


@router.post("/refresh", response_model=TokenResponse)
def refresh(body: RefreshRequest, db: Session = Depends(get_db)):
    payload = decode_token(body.refresh_token)
    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(401, "Refresh token tidak valid")

    subject_id = uuid.UUID(payload["sub"])
    role = payload["role"]
    if role == "warga":
        akun = db.get(Warga, subject_id)
        nama = akun.nama if akun and akun.email_verified else None
    else:
        akun = db.get(Ops, subject_id)
        nama = akun.nama if akun else None
    if nama is None:
        raise HTTPException(401, "Akun tidak ditemukan")
    return _tokens(subject_id, role, nama)


@router.post("/forgot-password", response_model=MessageResponse)
def forgot_password(body: EmailRequest, db: Session = Depends(get_db)):
    warga = db.query(Warga).filter(Warga.email == body.email, Warga.email_verified).first()
    if warga is not None:
        check_resend_cooldown(db, warga, "reset")
        create_and_send_otp(db, warga, "reset")
        db.commit()
    # Respons sama, biar tidak bocor email mana yang terdaftar
    return MessageResponse(message="Kalau email terdaftar, kode reset sudah dikirim.")


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(body: ResetPasswordRequest, db: Session = Depends(get_db)):
    warga = db.query(Warga).filter(Warga.email == body.email, Warga.email_verified).first()
    if warga is None:
        raise HTTPException(404, "Email tidak terdaftar")

    validate_otp(db, warga, body.kode_otp, "reset")
    warga.password_hash = hash_password(body.password_baru)
    db.commit()
    return MessageResponse(message="Password berhasil diganti. Silakan login.")
