# Bank Sampah Digital

Sistem bank sampah untuk proyek KKN. Warga menabung sampah, poin dihitung otomatis, dan poin ditukar jadi uang tunai lewat mekanisme QR code tatap muka.

- **Frontend**: Vue 3 + Vite + Tailwind CSS (deploy ke Vercel)
- **Backend**: FastAPI + SQLAlchemy + Alembic (deploy ke VPS via Docker)
- **Database**: PostgreSQL

## Struktur

```
/frontend   → aplikasi web (warga & ops)
/backend    → API FastAPI
docker-compose.yml → local dev / deploy (postgres + backend)
```

## Menjalankan Local Dev

### 1. Backend + Database

Cara termudah (Docker):

```bash
cp .env.example .env
docker compose up --build
```

API jalan di `http://localhost:8000` (dokumentasi otomatis di `/docs`). Migration Alembic dijalankan otomatis saat container start.

Tanpa Docker (butuh PostgreSQL jalan sendiri):

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env       # sesuaikan DATABASE_URL
alembic upgrade head
python seed.py                # buat akun ops: admin / admin123
uvicorn app.main:app --reload
```

### 2. Seed akun ops

Akun ops tidak bisa self-register, buat lewat seed:

```bash
# via docker:
docker compose exec backend python seed.py [username] [password] [nama]
# default: admin / admin123, plus 5 contoh jenis sampah
```

### 3. Frontend

```bash
cd frontend
npm install
cp .env.example .env          # VITE_API_URL=http://localhost:8000
npm run dev
```

Buka `http://localhost:5173`. Login ops ada di `/ops/login`.

### Catatan OTP saat dev

Kalau `SMTP_HOST` dikosongkan, email OTP **tidak dikirim** — kodenya dicetak di console/log backend (cari baris `[DEV EMAIL]`). Untuk kirim email beneran, isi `SMTP_*` di `.env` (Gmail: pakai App Password, port 587).

## Alur Penukaran Poin (QR)

1. Warga datang ke lokasi, ops buka menu **Penukaran** → cari warga → input poin → "Buat Permintaan Penukaran".
2. QR tampil full-screen di layar ops, berlaku ±3 menit.
3. Warga login di HP-nya sendiri → **Scan QR Penukaran** → scan layar ops.
4. Backend memverifikasi: token valid, belum expired, one-time use, dan **warga yang scan = warga di record penukaran** (inti keamanannya).
5. Status berubah `confirmed`, saldo terpotong otomatis, kedua layar update (polling 3 detik). Uang diserahkan tunai.
6. Token expired? Ops tinggal klik "Buat QR Baru".

## Deploy Production

### Backend (VPS, Docker + Caddy HTTPS otomatis)

Prasyarat: VPS dengan Docker + compose plugin, dan sebuah subdomain (misal `api.banksampahku.com`) yang DNS A record-nya sudah mengarah ke IP VPS. HTTPS **wajib** — kamera HP untuk scan QR hanya bisa dipakai dari halaman HTTPS.

```bash
git clone <repo> && cd bank-sampah
cp .env.example .env
nano .env    # WAJIB isi: APP_ENV=production, JWT_SECRET (acak!), SMTP_*, DOMAIN,
             #            POSTGRES_PASSWORD, CORS_ORIGINS=https://<app>.vercel.app
docker compose -f docker-compose.prod.yml up -d --build

# buat akun petugas (JANGAN pakai password default di production):
docker compose -f docker-compose.prod.yml exec backend python seed.py petugas1 "PasswordKuat!" "Nama Petugas"
```

Caddy otomatis mengurus sertifikat Let's Encrypt untuk `DOMAIN`; API langsung tersedia di `https://<DOMAIN>`. Migration jalan otomatis tiap kali container backend start. Port database tidak dipublish keluar. Di production, `/docs` dimatikan dan backend menolak start kalau `JWT_SECRET` masih default.

### Frontend (Vercel)

1. Push repo ke GitHub, import di Vercel, set **Root Directory = `frontend`** (framework: Vite, terdeteksi otomatis).
2. Tambahkan env `VITE_API_URL=https://<DOMAIN-backend>` lalu deploy.
3. Masukkan URL Vercel yang didapat ke `CORS_ORIGINS` di `.env` VPS, lalu `docker compose -f docker-compose.prod.yml up -d` lagi.

### Checklist sebelum dipakai warga

- [ ] `APP_ENV=production`, `JWT_SECRET` diganti nilai acak, `POSTGRES_PASSWORD` diganti
- [ ] SMTP terisi dan tes registrasi beneran menerima email OTP (Gmail: App Password, port 587; kuota kirim Gmail ±500 email/hari — cukup untuk skala RT/RW)
- [ ] `CORS_ORIGINS` berisi URL Vercel (tanpa slash di akhir)
- [ ] Akun ops dibuat dengan password kuat (bukan admin/admin123)
- [ ] Tes alur penuh dari 2 HP: daftar → setoran → penukaran QR
- [ ] Backup database terjadwal, contoh cron harian di VPS:
  `0 2 * * * cd /path/repo && docker compose -f docker-compose.prod.yml exec -T db pg_dump -U banksampah banksampah | gzip > /root/backup/banksampah-$(date +\%F).sql.gz`

### Pengaman yang sudah aktif di backend

- Password di-bcrypt; JWT access 30 menit + refresh 7 hari
- OTP expire 5 menit, maks 3x salah, cooldown kirim ulang 60 detik
- Rate limit endpoint auth 30 request/menit/IP (anti brute-force)
- QR token acak 32 byte, one-time use, expire 3 menit, dan hanya bisa dikonfirmasi oleh akun warga pemiliknya (dengan row-lock, aman dari double-scan)
- Saat gagal kirim email, transaksi dibatalkan dan user dapat pesan jelas (bukan error 500)

## Catatan implementasi (deviasi kecil dari skema awal)

- Tabel `otp_verifikasi` ditambah kolom `attempts` (untuk limit 3x percobaan salah) dan `purpose` (`register` / `reset` — dipakai juga untuk lupa password via kode OTP, bukan link).
- Lupa password disederhanakan jadi kode 6 digit via email (bukan link reset), sesuai izin di spesifikasi.
- Status QR expired ditandai *lazy* (saat status dicek/discan), tanpa background job.
