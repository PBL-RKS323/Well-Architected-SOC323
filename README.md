# RKSWATCH - Well-Architected SOC 323

Aplikasi e-commerce **RKSWATCH** berbasis Flask untuk PBL RKS-323 Politeknik Negeri Batam, dengan dokumentasi dan konfigurasi pendukung SOC berbasis Wazuh. Repository ini berisi aplikasi web sebagai aplikasi yang dipantau dan bukti pendukung SOC. Klaim integrasi SOC harus dibaca dari status bukti, bukan dari nama proyek.

## Mulai dari sini

1. Pakai branch `development` untuk pekerjaan baru.
2. Baca [CONTRIBUTING.md](CONTRIBUTING.md) untuk cara membuat branch dan pull request.
3. Jalankan aplikasi dan test dengan perintah pada bagian di bawah.
4. Baca [docs/context/README.md](docs/context/README.md) untuk urutan dokumen konteks.

## Status branch dan penilaian

- `main` adalah versi stabil untuk penilaian dan deployment setelah promosi dari `development`.
- `development` adalah branch integrasi tim dan tujuan pull request fitur atau perbaikan.
- Branch lama jangan dipakai untuk pekerjaan baru. Branch tersebut boleh dihapus tim setelah isinya terverifikasi masuk melalui pull request.
- Saat demo atau penilaian, sebutkan branch dan commit head yang dipakai. Fitur yang hanya ada di branch lain tidak boleh diklaim sebagai fitur branch penilaian.

Status saat ini: autentikasi, RBAC, katalog, keranjang, favorit/wishlist, checkout, upload bukti pembayaran, order admin, laporan, logging keamanan, validasi client dan server, CRUD kategori, REST API, antarmuka web RKSWATCH terpadu (`templates/` dan `static/`), CI, dan Docker sudah ada di `development`. Bukti OPNsense, Suricata, MISP, TheHive, Shuffle, dan log sampai Wazuh belum lengkap di repository. Lihat [keterlacakan kebutuhan](docs/TRACEABILITY.md) dan [indeks konteks](docs/context/README.md).

## Anggota tim

| No | Nama | NIM | Peran |
| --- | --- | --- | --- |
| 1 | Yudha Pratama | 4332501045 | Ketua Tim dan SOC Engineer |
| 2 | Pedro Juanda Sebayang | 4332501040 | Backend dan Database Admin |
| 3 | Ihsan Alfareno | 4332501048 | Network Security dan SOC Analyst |
| 4 | Ripasha Alvarisi Lirawanda | 4332501054 | System Analyst dan Penetration Tester |
| 5 | Intan Sri Diana | 4332501057 | Frontend dan DMZ Admin |

## Fitur utama

- **Autentikasi**: register, login, logout, verifikasi OTP email opsional, Google OAuth opsional, reset password, dan RBAC untuk admin, staff, dan customer.
- **Katalog**: beranda, jelajah produk, kategori, pencarian, filter (kategori, merek, rentang harga, promo), sorting, detail produk, ulasan pembeli, dan upload gambar produk.
- **Belanja**: keranjang, favorit/wishlist, checkout (kurir atau ambil di toko), kupon, upload bukti pembayaran, riwayat pesanan, dan detail pesanan.
- **Akun**: profil pengguna, foto profil, ubah nama/email/kata sandi, dan kelola alamat tersimpan.
- **Admin**: dashboard, CRUD produk dan kategori, verifikasi serta pemrosesan pesanan, moderasi ulasan, manajemen pengguna, dan laporan transaksi (CSV).
- **Keamanan**: proteksi CSRF, rate limiting, validasi upload gambar, header keamanan (CSP, X-Frame-Options, HSTS), audit log, dan sanitasi input.
- **REST API**: resource produk, kategori, keranjang, pesanan, profil, dan ringkasan admin. Lihat [docs/API.md](docs/API.md).

## Teknologi

- Python (CI memakai 3.13), Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-WTF, Flask-Login, Flask-Mail, dan Authlib.
- Tailwind CSS v4 (melalui CDN browser di `templates/base.html`) dengan font Inter dan aset RKSWATCH di `static/`.
- PostgreSQL untuk deployment, SQLite untuk pengembangan lokal bila `DATABASE_URL` tidak diisi.
- Docker Compose, Gunicorn, Nginx, Redis untuk rate limit, dan Wazuh untuk rencana atau integrasi SOC.

## Struktur folder

```text
.
|-- app.py                  # Entry point aplikasi Flask (create_app)
|-- config.py               # Konfigurasi aplikasi dari environment variable
|-- controllers/            # Logika setiap fitur (toko, auth, belanja, akun, admin, api)
|-- forms/                  # Validasi form server-side (WTForms)
|-- helpers/                # Utilitas upload aman, email, audit log, dan format
|-- middlewares/            # Autentikasi global dan pemeriksaan izin RBAC
|-- migrations/             # Riwayat migrasi database (Flask-Migrate / Alembic)
|-- models/                 # Model SQLAlchemy (User, Produk, Kategori, Pesanan, dll.)
|-- routes/                 # Definisi Blueprint Flask
|-- seed/                   # Data awal katalog dan seed database
|-- static/                 # Aset CSS, JS (app.js, rkswatch-gallery.js), gambar RKSWATCH, uploads
|-- templates/              # Template Jinja2 terpadu RKSWATCH (layouts, toko, auth, akun, admin)
|-- tests/                  # Pengujian otomatis pytest
|-- deploy/                 # Konfigurasi Nginx/systemd untuk deployment
|-- docs/                   # Dokumentasi arsitektur, keamanan, UI, dan kebutuhan backend
|-- infra/                  # Konfigurasi Infrastructure as Code (IaC)
|-- infrastructure/         # Konfigurasi jaringan dan pendukung SOC
|-- scripts/                # Skrip utilitas proyek
|-- docker-compose.yml      # Orkestrasi layanan container
|-- Dockerfile              # Build image aplikasi Flask
|-- requirements.txt        # Dependensi runtime
`-- requirements-dev.txt    # Dependensi pengembangan dan pengujian
```

## Cara menjalankan lokal

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env
# isi SECRET_KEY dan kredensial database lokal di .env
flask --app run db upgrade
flask --app run seed-admin
flask --app run seed-katalog
flask --app run run --host 127.0.0.1 --port 5000
```

Di Windows PowerShell, aktifkan virtual environment dengan `.venv\Scripts\Activate.ps1`.

## Cara menjalankan dengan Docker Compose

```bash
cp .env.example .env
# isi POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD, dan SECRET_KEY di .env
docker compose up --build
```

Aplikasi berjalan melalui Nginx pada port yang diatur di `docker-compose.yml`. Jangan commit file `.env`.

## Test dan pemeriksaan kualitas

```bash
pytest -q
ruff check app tests
bandit -r app -ll
pip-audit -r requirements.txt
```

CI GitHub Actions di `.github/workflows/ci.yml` menjalankan test dan memeriksa konfigurasi Docker Compose pada pull request ke `development` dan `main`.

## Dokumentasi

| File | Isi |
| --- | --- |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Alur branch, commit, review, dan syarat selesai. |
| [docs/context/README.md](docs/context/README.md) | Indeks konteks proyek dan urutan baca. |
| [docs/zona-subnet.md](docs/zona-subnet.md) | Nama resmi zona subnet Z01-DMZ sampai Z07-DB-Backup. |
| [docs/DESIGN.md](docs/DESIGN.md) | Desain sistem dan arsitektur aplikasi. |
| [docs/API.md](docs/API.md) | Dokumentasi REST API. |
| [docs/DEPLOY.md](docs/DEPLOY.md) | Panduan deployment. |
| [docs/INSTALASI.md](docs/INSTALASI.md) | Panduan instalasi aplikasi. |
| [docs/KEAMANAN.md](docs/KEAMANAN.md) | Catatan keamanan aplikasi. |
| [docs/KOMPONEN_UI.md](docs/KOMPONEN_UI.md) | Panduan palet warna dan komponen antarmuka RKSWATCH. |
| [docs/FRONTEND-KEBUTUHAN-BACKEND.md](docs/FRONTEND-KEBUTUHAN-BACKEND.md) | Catatan field opsional backend untuk fitur lanjutan UI RKSWATCH. |
| [docs/PANDUAN-KODE.md](docs/PANDUAN-KODE.md) | Panduan memahami struktur kode untuk tim. |
| [docs/TRACEABILITY.md](docs/TRACEABILITY.md) | Keterlacakan kebutuhan dan bukti. |
| [docs/ceklist-tugas.md](docs/ceklist-tugas.md) | Ceklis progres tugas. |
| [CHANGELOG.md](CHANGELOG.md) | Catatan perubahan. |

## Batasan bukti SOC

Repository ini memuat aplikasi, konfigurasi, dan dokumentasi. Integrasi SOC hanya boleh diklaim bila ada bukti runtime, misalnya log Wazuh, alert, case, atau hasil uji yang tersimpan. Tanpa bukti itu, statusnya adalah rencana atau konfigurasi, bukan integrasi yang terbukti.

## Lisensi

Proyek akademik Politeknik Negeri Batam. Gunakan sesuai ketentuan kampus dan tim.
