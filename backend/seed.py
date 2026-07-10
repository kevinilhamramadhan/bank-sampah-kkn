"""Seed akun ops + contoh jenis sampah.

Pakai:  python seed.py [username] [password] [nama]
Default: admin / admin123 / "Petugas Bank Sampah"
"""
import sys

from app.database import SessionLocal
from app.models import JenisSampah, KategoriSampah, Ops
from app.security import hash_password

JENIS_AWAL = [
    ("Botol Plastik (PET)", KategoriSampah.anorganik, 30),
    ("Kardus", KategoriSampah.anorganik, 20),
    ("Kertas", KategoriSampah.anorganik, 15),
    ("Kaleng Aluminium", KategoriSampah.anorganik, 50),
    ("Sampah Organik", KategoriSampah.organik, 5),
]


def main():
    username = sys.argv[1] if len(sys.argv) > 1 else "admin"
    password = sys.argv[2] if len(sys.argv) > 2 else "admin123"
    nama = sys.argv[3] if len(sys.argv) > 3 else "Petugas Bank Sampah"

    db = SessionLocal()
    try:
        if db.query(Ops).filter(Ops.username == username).first():
            print(f"Akun ops '{username}' sudah ada, dilewati.")
        else:
            db.add(Ops(username=username, password_hash=hash_password(password), nama=nama))
            print(f"Akun ops dibuat: {username} / {password}")

        if db.query(JenisSampah).count() == 0:
            for nama_jenis, kategori, poin in JENIS_AWAL:
                db.add(JenisSampah(nama=nama_jenis, kategori=kategori, poin_per_kg=poin))
            print(f"{len(JENIS_AWAL)} jenis sampah contoh ditambahkan.")

        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    main()
