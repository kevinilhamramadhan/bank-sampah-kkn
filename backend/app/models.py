import enum
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class KategoriSampah(str, enum.Enum):
    organik = "organik"
    anorganik = "anorganik"
    b3 = "b3"


class StatusPenukaran(str, enum.Enum):
    pending = "pending"
    confirmed = "confirmed"
    expired = "expired"
    cancelled = "cancelled"


class Warga(Base):
    __tablename__ = "warga"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    nama: Mapped[str] = mapped_column(String(100))
    no_hp: Mapped[str] = mapped_column(String(20))
    alamat: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    email_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    saldo_poin: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class OtpVerifikasi(Base):
    __tablename__ = "otp_verifikasi"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    warga_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("warga.id"))
    kode_otp: Mapped[str] = mapped_column(String(6))
    # 'register' = verifikasi email, 'reset' = lupa password
    purpose: Mapped[str] = mapped_column(String(20), default="register")
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    expired_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    is_used: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    warga: Mapped[Warga] = relationship()


class Ops(Base):
    __tablename__ = "ops"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    nama: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class JenisSampah(Base):
    __tablename__ = "jenis_sampah"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    nama: Mapped[str] = mapped_column(String(100))
    kategori: Mapped[KategoriSampah] = mapped_column(Enum(KategoriSampah, name="kategori_sampah"))
    poin_per_kg: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Setoran(Base):
    __tablename__ = "setoran"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    warga_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("warga.id"))
    ops_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("ops.id"))
    total_poin: Mapped[int] = mapped_column(Integer)
    tanggal: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    warga: Mapped[Warga] = relationship()
    ops: Mapped[Ops] = relationship()
    details: Mapped[list["SetoranDetail"]] = relationship(back_populates="setoran")


class SetoranDetail(Base):
    __tablename__ = "setoran_detail"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    setoran_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("setoran.id"))
    jenis_sampah_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("jenis_sampah.id"))
    berat_kg: Mapped[Decimal] = mapped_column(Numeric(8, 2))
    poin: Mapped[int] = mapped_column(Integer)

    setoran: Mapped[Setoran] = relationship(back_populates="details")
    jenis_sampah: Mapped[JenisSampah] = relationship()


class Penukaran(Base):
    __tablename__ = "penukaran"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    warga_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("warga.id"))
    ops_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("ops.id"))
    poin_ditukar: Mapped[int] = mapped_column(Integer)
    jumlah_rupiah: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[StatusPenukaran] = mapped_column(
        Enum(StatusPenukaran, name="status_penukaran"), default=StatusPenukaran.pending
    )
    qr_token: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    token_expired_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    confirmed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    warga: Mapped[Warga] = relationship()
    ops: Mapped[Ops] = relationship()
