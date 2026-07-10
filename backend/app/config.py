from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # "dev" atau "production" — di production, JWT_SECRET default ditolak saat start
    app_env: str = "dev"
    database_url: str = "postgresql+psycopg://banksampah:banksampah@localhost:5432/banksampah"
    jwt_secret: str = "rahasia-ganti-di-produksi"
    access_token_minutes: int = 30
    refresh_token_days: int = 7
    otp_expire_minutes: int = 5
    otp_max_attempts: int = 3
    otp_resend_cooldown_seconds: int = 60
    qr_token_expire_minutes: int = 3

    # Kosongkan SMTP_HOST saat dev -> kode OTP dicetak ke console backend
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_pass: str = ""
    smtp_from: str = "Bank Sampah <no-reply@banksampah.local>"

    # Dipisah koma, contoh: "http://localhost:5173,https://banksampah.vercel.app"
    cors_origins: str = "http://localhost:5173"


settings = Settings()
