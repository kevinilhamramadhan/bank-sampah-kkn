# Prompt untuk Claude Code — Sistem Bank Sampah Digital

## Konteks Proyek

Ini proyek KKN (bukan produksi enterprise) — prioritas: **jalan, gampang diakses warga, gak perlu over-engineered**. Sistem dipakai oleh dua aktor:

- **Warga**: memantau poin sampah yang mereka kumpulkan, bisa ditukar jadi uang.
- **Ops** (pengelola bank sampah): mendata sampah yang masuk, sistem otomatis hitung poin, dan memproses penukaran poin warga.

Penukaran poin **wajib dilakukan tatap muka** antara warga dan ops. Ini diwujudkan lewat mekanisme QR code (detail di bawah), bukan sekadar aturan di kertas.

## Tech Stack

- **Frontend**: Vue 3 (Composition API) + Vite + Tailwind CSS — deploy ke Vercel
- **Backend**: FastAPI (Python) + SQLAlchemy + Alembic — deploy ke VPS (Docker), untuk sekarang jalankan local dev dulu
- **Database**: PostgreSQL
- **Auth**: JWT (access + refresh token) — karena frontend & backend beda origin (Vercel vs VPS)
- **OTP registrasi**: lewat email, kode 6 digit, expire 5 menit
- **QR Code**: dipakai khusus di alur penukaran poin (bukan untuk login)

## Aktor & Role

Cukup 2 tipe akun, jangan bikin sistem role/permission yang rumit:
- `warga` — self-registrasi via OTP email
- `ops` — akun dibuat manual/seed, tidak ada self-registrasi (jumlah petugas sedikit, harus dikontrol)

## Fitur

### 1. Registrasi & Login Warga
- Form: nama, no HP, alamat/RT-RW, email, password
- Submit → sistem kirim OTP 6 digit ke email
- Verifikasi OTP: expire 5 menit, maksimal 3x percobaan salah, tombol kirim ulang dengan cooldown 60 detik
- Verifikasi sukses → akun aktif, auto-login
- Login pakai email + password
- Lupa password: kirim link reset via email (boleh disederhanakan)

### 2. Login Ops
- Username + password, tidak ada registrasi mandiri

### 3. Dashboard Warga
- Saldo poin saat ini
- Riwayat setoran (tanggal, jenis sampah, berat, poin)
- Riwayat penukaran (tanggal, poin ditukar, nominal, status)
- Info tarif poin per jenis sampah (read-only, transparansi)

### 4. Ops — Input Setoran Sampah
- Cari warga (nama/no HP, search-as-you-type)
- Input 1+ jenis sampah + berat (kg) per jenis dalam satu setoran
- Sistem otomatis hitung poin = berat × poin_per_kg, lalu total masuk ke saldo warga
- Riwayat semua setoran yang pernah diinput ops

### 5. Ops — Master Data Jenis Sampah
- CRUD: nama, kategori (organik/anorganik/B3), poin per kg
- Hanya ops yang bisa akses

### 6. Penukaran Poin via QR Code (fitur paling penting — ikuti alur ini persis)

1. Warga datang ke lokasi, bilang ke ops mau nuker poin.
2. Ops buka menu "Penukaran Poin", cari & pilih akun warga tsb.
3. Ops input jumlah poin yang mau ditukar (validasi saldo cukup).
4. Ops klik "Buat Permintaan Penukaran" → sistem:
   - Buat record baru di tabel `penukaran`, status `pending`
   - Generate token unik (UUID/`secrets.token_urlsafe`), expire pendek (± 3 menit)
   - Generate QR code yang meng-encode token tsb
5. QR ditampilkan besar di layar ops (modal/full-screen, gampang di-scan).
6. Warga login di HP-nya sendiri (device/akun sendiri), buka fitur "Scan QR Penukaran".
7. Warga scan QR yang tampil di layar ops.
8. Frontend warga kirim token hasil scan + JWT warga yang sedang login ke backend.
9. Backend verifikasi:
   - Token valid & belum expire
   - Token belum pernah dipakai (one-time use)
   - `warga_id` yang login sama persis dengan `warga_id` di record penukaran — **ini inti mekanisme keamanannya**, memastikan yang scan benar pemilik akun.
10. Valid → status `confirmed`, saldo poin warga dikurangi otomatis, `confirmed_at` dicatat.
11. Ops & warga sama-sama lihat update status (polling sederhana tiap 3-5 detik cukup, tidak perlu WebSocket).
12. Ops kasih uang cash secara manual (di luar sistem).
13. Kalau token expire sebelum discan, ops generate ulang QR baru.

## Skema Database (PostgreSQL via SQLAlchemy)

```
warga
  id (uuid, pk), nama, no_hp, alamat, email (unique),
  password_hash, email_verified (bool), saldo_poin (int, default 0),
  created_at

otp_verifikasi
  id (uuid, pk), warga_id (fk), kode_otp (varchar 6),
  expired_at, is_used (bool), created_at

ops
  id (uuid, pk), username (unique), password_hash, nama, created_at

jenis_sampah
  id (uuid, pk), nama, kategori (enum: organik/anorganik/b3),
  poin_per_kg (int), created_at

setoran
  id (uuid, pk), warga_id (fk), ops_id (fk), total_poin (int), tanggal (timestamp)

setoran_detail
  id (uuid, pk), setoran_id (fk), jenis_sampah_id (fk),
  berat_kg (decimal), poin (int)

penukaran
  id (uuid, pk), warga_id (fk), ops_id (fk), poin_ditukar (int),
  jumlah_rupiah (int, nullable), status (enum: pending/confirmed/expired/cancelled),
  qr_token (varchar, unique), token_expired_at (timestamp),
  confirmed_at (timestamp, nullable), created_at
```

## Struktur API (garis besar)

**Auth**
- `POST /auth/register`
- `POST /auth/verify-otp`
- `POST /auth/resend-otp`
- `POST /auth/login` (warga)
- `POST /auth/ops/login`
- `POST /auth/refresh`

**Warga**
- `GET /warga/me`
- `GET /warga/me/setoran`
- `GET /warga/me/penukaran`
- `GET /jenis-sampah` (public read, transparansi tarif)

**Ops**
- `GET/POST/PUT/DELETE /ops/jenis-sampah`
- `GET /ops/warga?search=`
- `POST /ops/setoran`
- `GET /ops/setoran`
- `POST /ops/penukaran` (bikin request + generate QR token)
- `GET /ops/penukaran/:id/status` (polling)

**Penukaran (scan, auth: warga JWT)**
- `POST /penukaran/scan` (body: token) → verifikasi & konfirmasi

## Struktur Proyek (Monorepo)

```
/bank-sampah
  /frontend      → Vue 3 + Vite + Tailwind, deploy ke Vercel
  /backend       → FastAPI, deploy ke VPS via Docker
  docker-compose.yml   (local dev: backend + postgres)
  .env.example
  README.md
```

Backend perlu env: `DATABASE_URL`, `JWT_SECRET`, `SMTP_HOST/PORT/USER/PASS` (buat kirim OTP — pakai Gmail SMTP atau Resend/Mailtrap buat dev). Setup CORS di FastAPI karena frontend & backend beda origin.

## Batasan & Simplifikasi (wajib dipatuhi — ini proyek KKN, bukan produksi)

- Monolith FastAPI, jangan microservices
- Polling 3-5 detik cukup buat status QR, jangan WebSocket
- Cukup 2 tipe akun (warga & ops), jangan bikin RBAC kompleks
- Tidak perlu payment gateway — uang dikasih manual cash
- Tetap validasi dasar yang wajar: bcrypt buat password, JWT expire wajar, OTP expire & limit percobaan
- Testing manual cukup, automated test opsional kalau sempat
- Desain frontend mobile-first — warga mayoritas akses dari HP

## Urutan Pengerjaan yang Diminta

1. Setup struktur monorepo di atas + `docker-compose.yml` untuk local dev (postgres + backend)
2. Model SQLAlchemy + migration Alembic sesuai skema di atas
3. Endpoint auth lengkap (register, OTP email, login, JWT refresh)
4. Endpoint ops (jenis sampah CRUD, setoran, penukaran + generate QR token)
5. Endpoint scan QR + verifikasi kepemilikan
6. Halaman frontend auth (register, verifikasi OTP, login) — terpisah untuk warga & ops
7. Dashboard warga (saldo, riwayat setoran & penukaran)
8. Dashboard ops (input setoran, kelola jenis sampah, proses penukaran + tampilan QR full-screen)
9. Halaman scan QR di sisi warga (pakai library seperti `vue-qrcode-reader` atau `html5-qrcode`)
10. Styling Tailwind, mobile-friendly, bahasa Indonesia di semua UI

Kalau ada bagian yang ambigu saat develop (struktur folder, naming convention, dsb), tanya dulu sebelum ambil keputusan besar.
