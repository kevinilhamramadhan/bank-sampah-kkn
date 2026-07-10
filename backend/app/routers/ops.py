import secrets
import uuid
from datetime import datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from ..config import settings
from ..database import get_db
from ..deps import get_current_ops
from ..models import (
    JenisSampah,
    Ops,
    Penukaran,
    Setoran,
    SetoranDetail,
    StatusPenukaran,
    Warga,
)
from ..schemas import (
    JenisSampahIn,
    JenisSampahOut,
    MessageResponse,
    PenukaranIn,
    PenukaranOut,
    PenukaranStatusOut,
    SetoranIn,
    SetoranOut,
    WargaSearchOut,
)
from .warga import setoran_to_out

router = APIRouter(prefix="/ops", tags=["ops"], dependencies=[Depends(get_current_ops)])


# ---------- Master data jenis sampah ----------

@router.get("/jenis-sampah", response_model=list[JenisSampahOut])
def list_jenis(db: Session = Depends(get_db)):
    return db.query(JenisSampah).order_by(JenisSampah.nama).all()


@router.post("/jenis-sampah", response_model=JenisSampahOut, status_code=201)
def create_jenis(body: JenisSampahIn, db: Session = Depends(get_db)):
    jenis = JenisSampah(**body.model_dump())
    db.add(jenis)
    db.commit()
    return jenis


@router.put("/jenis-sampah/{jenis_id}", response_model=JenisSampahOut)
def update_jenis(jenis_id: uuid.UUID, body: JenisSampahIn, db: Session = Depends(get_db)):
    jenis = db.get(JenisSampah, jenis_id)
    if jenis is None:
        raise HTTPException(404, "Jenis sampah tidak ditemukan")
    for k, v in body.model_dump().items():
        setattr(jenis, k, v)
    db.commit()
    return jenis


@router.delete("/jenis-sampah/{jenis_id}", response_model=MessageResponse)
def delete_jenis(jenis_id: uuid.UUID, db: Session = Depends(get_db)):
    jenis = db.get(JenisSampah, jenis_id)
    if jenis is None:
        raise HTTPException(404, "Jenis sampah tidak ditemukan")
    try:
        db.delete(jenis)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(400, "Jenis sampah sudah dipakai di riwayat setoran, tidak bisa dihapus")
    return MessageResponse(message="Jenis sampah dihapus")


# ---------- Cari warga ----------

@router.get("/warga", response_model=list[WargaSearchOut])
def cari_warga(search: str = Query(default="", max_length=100), db: Session = Depends(get_db)):
    q = db.query(Warga).filter(Warga.email_verified)
    if search:
        like = f"%{search}%"
        q = q.filter(or_(Warga.nama.ilike(like), Warga.no_hp.ilike(like)))
    return q.order_by(Warga.nama).limit(20).all()


# ---------- Setoran ----------

@router.post("/setoran", response_model=SetoranOut, status_code=201)
def input_setoran(
    body: SetoranIn,
    db: Session = Depends(get_db),
    ops: Ops = Depends(get_current_ops),
):
    warga = db.get(Warga, body.warga_id, with_for_update=True)
    if warga is None or not warga.email_verified:
        raise HTTPException(404, "Warga tidak ditemukan")

    setoran = Setoran(warga_id=warga.id, ops_id=ops.id, total_poin=0)
    db.add(setoran)
    db.flush()

    total = 0
    for item in body.items:
        jenis = db.get(JenisSampah, item.jenis_sampah_id)
        if jenis is None:
            raise HTTPException(404, "Ada jenis sampah yang tidak ditemukan")
        poin = int(
            (item.berat_kg * jenis.poin_per_kg).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        )
        total += poin
        db.add(
            SetoranDetail(
                setoran_id=setoran.id,
                jenis_sampah_id=jenis.id,
                berat_kg=item.berat_kg,
                poin=poin,
            )
        )

    setoran.total_poin = total
    warga.saldo_poin += total
    db.commit()

    setoran = (
        db.query(Setoran)
        .options(joinedload(Setoran.details).joinedload(SetoranDetail.jenis_sampah))
        .filter(Setoran.id == setoran.id)
        .one()
    )
    return setoran_to_out(setoran, with_warga=True)


@router.get("/setoran", response_model=list[SetoranOut])
def riwayat_setoran(db: Session = Depends(get_db)):
    rows = (
        db.query(Setoran)
        .options(
            joinedload(Setoran.details).joinedload(SetoranDetail.jenis_sampah),
            joinedload(Setoran.warga),
        )
        .order_by(Setoran.tanggal.desc())
        .limit(100)
        .all()
    )
    return [setoran_to_out(s, with_warga=True) for s in rows]


# ---------- Penukaran poin ----------

@router.post("/penukaran", response_model=PenukaranOut, status_code=201)
def buat_penukaran(
    body: PenukaranIn,
    db: Session = Depends(get_db),
    ops: Ops = Depends(get_current_ops),
):
    warga = db.get(Warga, body.warga_id)
    if warga is None or not warga.email_verified:
        raise HTTPException(404, "Warga tidak ditemukan")
    if body.poin_ditukar > warga.saldo_poin:
        raise HTTPException(400, f"Saldo poin tidak cukup (saldo: {warga.saldo_poin})")

    penukaran = Penukaran(
        warga_id=warga.id,
        ops_id=ops.id,
        poin_ditukar=body.poin_ditukar,
        jumlah_rupiah=body.jumlah_rupiah,
        qr_token=secrets.token_urlsafe(32),
        token_expired_at=datetime.now(timezone.utc)
        + timedelta(minutes=settings.qr_token_expire_minutes),
    )
    db.add(penukaran)
    db.commit()
    return PenukaranOut(
        id=penukaran.id,
        warga_nama=warga.nama,
        poin_ditukar=penukaran.poin_ditukar,
        jumlah_rupiah=penukaran.jumlah_rupiah,
        status=penukaran.status,
        qr_token=penukaran.qr_token,
        token_expired_at=penukaran.token_expired_at,
        confirmed_at=None,
        created_at=penukaran.created_at,
    )


@router.get("/penukaran/{penukaran_id}/status", response_model=PenukaranStatusOut)
def status_penukaran(penukaran_id: uuid.UUID, db: Session = Depends(get_db)):
    penukaran = db.get(Penukaran, penukaran_id)
    if penukaran is None:
        raise HTTPException(404, "Penukaran tidak ditemukan")

    # Lazy expire: kalau lewat batas waktu dan belum discan, tandai expired
    if (
        penukaran.status == StatusPenukaran.pending
        and penukaran.token_expired_at < datetime.now(timezone.utc)
    ):
        penukaran.status = StatusPenukaran.expired
        db.commit()
    return penukaran
