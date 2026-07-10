import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routers import auth, ops, penukaran, warga

DEFAULT_SECRET = "rahasia-ganti-di-produksi"

if settings.app_env == "production":
    if settings.jwt_secret == DEFAULT_SECRET:
        raise RuntimeError(
            "JWT_SECRET masih nilai default! Isi JWT_SECRET di .env dengan nilai acak, "
            'contoh: python -c "import secrets; print(secrets.token_urlsafe(32))"'
        )
    if not settings.smtp_host:
        logging.getLogger("banksampah").warning(
            "SMTP_HOST kosong di production: email OTP tidak akan terkirim ke warga, "
            "hanya tercetak di log backend."
        )

docs_kwargs = {} if settings.app_env != "production" else {"docs_url": None, "redoc_url": None, "openapi_url": None}
app = FastAPI(title="Bank Sampah API", **docs_kwargs)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(warga.router)
app.include_router(ops.router)
app.include_router(penukaran.router)


@app.get("/health")
def health():
    return {"status": "ok"}
