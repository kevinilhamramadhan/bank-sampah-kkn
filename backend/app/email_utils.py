import logging
import smtplib
from email.message import EmailMessage

from .config import settings

logger = logging.getLogger("banksampah.email")


def send_email(to: str, subject: str, body: str) -> None:
    """Kirim email via SMTP. Kalau SMTP_HOST kosong (mode dev), isi email
    hanya dicetak ke log backend supaya OTP tetap bisa dibaca."""
    if not settings.smtp_host:
        logger.warning("[DEV] Email ke %s | %s | %s", to, subject, body)
        print(f"[DEV EMAIL] ke={to} | {subject} | {body}", flush=True)
        return

    msg = EmailMessage()
    msg["From"] = settings.smtp_from
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)

    if settings.smtp_port == 465:
        with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port) as smtp:
            smtp.login(settings.smtp_user, settings.smtp_pass)
            smtp.send_message(msg)
    else:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as smtp:
            smtp.starttls()
            smtp.login(settings.smtp_user, settings.smtp_pass)
            smtp.send_message(msg)


def send_otp_email(to: str, kode: str, purpose: str) -> None:
    if purpose == "reset":
        subject = "Kode Reset Password - Bank Sampah"
        body = (
            f"Kode reset password kamu: {kode}\n"
            f"Berlaku {settings.otp_expire_minutes} menit. "
            "Abaikan email ini kalau kamu tidak meminta reset password."
        )
    else:
        subject = "Kode Verifikasi - Bank Sampah"
        body = (
            f"Kode verifikasi pendaftaran kamu: {kode}\n"
            f"Berlaku {settings.otp_expire_minutes} menit."
        )
    send_email(to, subject, body)
