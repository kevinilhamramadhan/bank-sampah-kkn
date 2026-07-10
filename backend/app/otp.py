import secrets
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from .config import settings
from .email_utils import send_otp_email
from .models import OtpVerifikasi, Warga


def create_and_send_otp(db: Session, warga: Warga, purpose: str) -> None:
    """Nonaktifkan OTP lama untuk purpose yang sama, buat kode baru, kirim email."""
    db.execute(
        update(OtpVerifikasi)
        .where(
            OtpVerifikasi.warga_id == warga.id,
            OtpVerifikasi.purpose == purpose,
            OtpVerifikasi.is_used.is_(False),
        )
        .values(is_used=True)
    )
    kode = f"{secrets.randbelow(1_000_000):06d}"
    db.add(
        OtpVerifikasi(
            warga_id=warga.id,
            kode_otp=kode,
            purpose=purpose,
            expired_at=datetime.now(timezone.utc) + timedelta(minutes=settings.otp_expire_minutes),
        )
    )
    try:
        send_otp_email(warga.email, kode, purpose)
    except Exception as exc:  # SMTP error, jaringan, kredensial salah, dll.
        raise HTTPException(
            502, "Gagal mengirim email OTP. Coba lagi sebentar lagi atau hubungi petugas."
        ) from exc


def check_resend_cooldown(db: Session, warga: Warga, purpose: str) -> None:
    last = (
        db.query(OtpVerifikasi)
        .filter(OtpVerifikasi.warga_id == warga.id, OtpVerifikasi.purpose == purpose)
        .order_by(OtpVerifikasi.created_at.desc())
        .first()
    )
    if last is not None:
        elapsed = datetime.now(timezone.utc) - last.created_at
        remaining = settings.otp_resend_cooldown_seconds - int(elapsed.total_seconds())
        if remaining > 0:
            raise HTTPException(429, f"Tunggu {remaining} detik sebelum kirim ulang kode")


def validate_otp(db: Session, warga: Warga, kode: str, purpose: str) -> None:
    """Cek kode OTP terakhir. Salah -> tambah attempts (maks 3), lolos -> tandai terpakai."""
    otp = (
        db.query(OtpVerifikasi)
        .filter(
            OtpVerifikasi.warga_id == warga.id,
            OtpVerifikasi.purpose == purpose,
            OtpVerifikasi.is_used.is_(False),
        )
        .order_by(OtpVerifikasi.created_at.desc())
        .first()
    )
    if otp is None or otp.expired_at < datetime.now(timezone.utc):
        raise HTTPException(400, "Kode OTP tidak ditemukan atau sudah kadaluarsa. Silakan kirim ulang.")

    if otp.kode_otp != kode:
        otp.attempts += 1
        if otp.attempts >= settings.otp_max_attempts:
            otp.is_used = True
            db.commit()
            raise HTTPException(400, "Terlalu banyak percobaan salah. Silakan kirim ulang kode.")
        db.commit()
        sisa = settings.otp_max_attempts - otp.attempts
        raise HTTPException(400, f"Kode OTP salah. Sisa {sisa} percobaan.")

    otp.is_used = True
