from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..deps import get_current_warga
from ..models import JenisSampah, Penukaran, Setoran, SetoranDetail, Warga
from ..schemas import (
    JenisSampahOut,
    PenukaranOut,
    SetoranDetailOut,
    SetoranOut,
    WargaOut,
)

router = APIRouter(tags=["warga"])


def setoran_to_out(s: Setoran, with_warga: bool = False) -> SetoranOut:
    return SetoranOut(
        id=s.id,
        tanggal=s.tanggal,
        total_poin=s.total_poin,
        warga_nama=s.warga.nama if with_warga else None,
        details=[
            SetoranDetailOut(
                jenis_sampah=d.jenis_sampah.nama,
                kategori=d.jenis_sampah.kategori,
                berat_kg=d.berat_kg,
                poin=d.poin,
            )
            for d in s.details
        ],
    )


@router.get("/warga/me", response_model=WargaOut)
def me(warga: Warga = Depends(get_current_warga)):
    return warga


@router.get("/warga/me/setoran", response_model=list[SetoranOut])
def riwayat_setoran(
    warga: Warga = Depends(get_current_warga), db: Session = Depends(get_db)
):
    rows = (
        db.query(Setoran)
        .options(joinedload(Setoran.details).joinedload(SetoranDetail.jenis_sampah))
        .filter(Setoran.warga_id == warga.id)
        .order_by(Setoran.tanggal.desc())
        .limit(100)
        .all()
    )
    return [setoran_to_out(s) for s in rows]


@router.get("/warga/me/penukaran", response_model=list[PenukaranOut])
def riwayat_penukaran(
    warga: Warga = Depends(get_current_warga), db: Session = Depends(get_db)
):
    rows = (
        db.query(Penukaran)
        .filter(Penukaran.warga_id == warga.id)
        .order_by(Penukaran.created_at.desc())
        .limit(100)
        .all()
    )
    # qr_token tidak ikut dikirim ke warga
    return [
        PenukaranOut(
            id=p.id,
            poin_ditukar=p.poin_ditukar,
            jumlah_rupiah=p.jumlah_rupiah,
            status=p.status,
            confirmed_at=p.confirmed_at,
            created_at=p.created_at,
        )
        for p in rows
    ]


@router.get("/jenis-sampah", response_model=list[JenisSampahOut])
def tarif_publik(db: Session = Depends(get_db)):
    return db.query(JenisSampah).order_by(JenisSampah.nama).all()
