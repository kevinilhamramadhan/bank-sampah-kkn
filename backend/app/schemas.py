import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, EmailStr, Field

from .models import KategoriSampah, StatusPenukaran


# ---------- Auth ----------

class RegisterRequest(BaseModel):
    nama: str = Field(min_length=2, max_length=100)
    no_hp: str = Field(min_length=8, max_length=20)
    alamat: str = Field(min_length=3, max_length=255)
    email: EmailStr
    password: str = Field(min_length=6, max_length=72)


class VerifyOtpRequest(BaseModel):
    email: EmailStr
    kode_otp: str = Field(min_length=6, max_length=6)


class EmailRequest(BaseModel):
    email: EmailStr


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class OpsLoginRequest(BaseModel):
    username: str
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class ResetPasswordRequest(BaseModel):
    email: EmailStr
    kode_otp: str = Field(min_length=6, max_length=6)
    password_baru: str = Field(min_length=6, max_length=72)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    role: str
    nama: str


class MessageResponse(BaseModel):
    message: str


# ---------- Warga ----------

class WargaOut(BaseModel):
    id: uuid.UUID
    nama: str
    no_hp: str
    alamat: str
    email: EmailStr
    saldo_poin: int

    model_config = {"from_attributes": True}


class WargaSearchOut(BaseModel):
    id: uuid.UUID
    nama: str
    no_hp: str
    alamat: str
    saldo_poin: int

    model_config = {"from_attributes": True}


# ---------- Jenis Sampah ----------

class JenisSampahIn(BaseModel):
    nama: str = Field(min_length=2, max_length=100)
    kategori: KategoriSampah
    poin_per_kg: int = Field(gt=0)


class JenisSampahOut(JenisSampahIn):
    id: uuid.UUID

    model_config = {"from_attributes": True}


# ---------- Setoran ----------

class SetoranItemIn(BaseModel):
    jenis_sampah_id: uuid.UUID
    berat_kg: Decimal = Field(gt=0, le=Decimal("10000"))


class SetoranIn(BaseModel):
    warga_id: uuid.UUID
    items: list[SetoranItemIn] = Field(min_length=1)


class SetoranDetailOut(BaseModel):
    jenis_sampah: str
    kategori: KategoriSampah
    berat_kg: Decimal
    poin: int


class SetoranOut(BaseModel):
    id: uuid.UUID
    tanggal: datetime
    total_poin: int
    warga_nama: str | None = None
    details: list[SetoranDetailOut]


# ---------- Penukaran ----------

class PenukaranIn(BaseModel):
    warga_id: uuid.UUID
    poin_ditukar: int = Field(gt=0)
    jumlah_rupiah: int | None = Field(default=None, ge=0)


class PenukaranOut(BaseModel):
    id: uuid.UUID
    warga_nama: str | None = None
    poin_ditukar: int
    jumlah_rupiah: int | None
    status: StatusPenukaran
    qr_token: str | None = None
    token_expired_at: datetime | None = None
    confirmed_at: datetime | None = None
    created_at: datetime


class PenukaranStatusOut(BaseModel):
    id: uuid.UUID
    status: StatusPenukaran
    confirmed_at: datetime | None


class ScanRequest(BaseModel):
    token: str


class ScanResponse(BaseModel):
    message: str
    poin_ditukar: int
    jumlah_rupiah: int | None
    saldo_poin: int
