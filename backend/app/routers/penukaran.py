from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_warga
from ..models import Penukaran, StatusPenukaran, Warga
from ..schemas import ScanRequest, ScanResponse

router = APIRouter(prefix="/penukaran", tags=["penukaran"])


@router.post("/scan", response_model=ScanResponse)
def scan_qr(
    body: ScanRequest,
    db: Session = Depends(get_db),
    warga: Warga = Depends(get_current_warga),
):
    penukaran = (
        db.query(Penukaran)
        .filter(Penukaran.qr_token == body.token)
        .with_for_update()
        .first()
    )
    if penukaran is None:
        raise HTTPException(404, "QR tidak dikenali")

    # One-time use: hanya status pending yang bisa dikonfirmasi
    if penukaran.status != StatusPenukaran.pending:
        raise HTTPException(400, "QR sudah tidak berlaku (sudah dipakai atau dibatalkan)")

    if penukaran.token_expired_at < datetime.now(timezone.utc):
        penukaran.status = StatusPenukaran.expired
        db.commit()
        raise HTTPException(400, "QR sudah kadaluarsa. Minta ops membuat QR baru.")

    # Inti keamanan: yang scan harus pemilik akun yang tercatat di penukaran
    if penukaran.warga_id != warga.id:
        raise HTTPException(403, "QR ini bukan untuk akun kamu")

    warga_locked = db.get(Warga, warga.id, with_for_update=True)
    if penukaran.poin_ditukar > warga_locked.saldo_poin:
        raise HTTPException(400, "Saldo poin sudah tidak mencukupi")

    warga_locked.saldo_poin -= penukaran.poin_ditukar
    penukaran.status = StatusPenukaran.confirmed
    penukaran.confirmed_at = datetime.now(timezone.utc)
    db.commit()

    return ScanResponse(
        message="Penukaran berhasil dikonfirmasi",
        poin_ditukar=penukaran.poin_ditukar,
        jumlah_rupiah=penukaran.jumlah_rupiah,
        saldo_poin=warga_locked.saldo_poin,
    )
