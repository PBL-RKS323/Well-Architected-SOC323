# Well Architected SOC 323

Proyek PBL RKS-323 Politeknik Negeri Batam: aplikasi e-commerce Elektronik Store berbasis Flask dan bukti pendukung SOC. Aplikasi web adalah aplikasi yang dipantau, bukan bukti bahwa seluruh rantai SOC sudah teruji ujung ke ujung.

## Mulai dari sini

1. Pakai branch `development` untuk pekerjaan baru.
2. Baca [CONTRIBUTING.md](CONTRIBUTING.md) untuk cara membuat branch dan pull request.
3. Jalankan aplikasi dan test dengan perintah pada bagian di bawah.
4. Baca [docs/context/README.md](docs/context/README.md) untuk urutan dokumen konteks.

## Status branch dan penilaian

- `main`: versi stabil yang dinilai dan di-deploy setelah promosi dari `development`.
- `development`: branch integrasi tim. Pull request fitur dan perbaikan ditujukan ke sini. Perbaikan audit dan workflow CI sudah masuk ke branch ini.
- Branch lama jangan dipakai untuk pekerjaan baru. Branch tersebut boleh dihapus tim setelah isinya terverifikasi masuk melalui pull request.
- Demo dan penilaian harus menyebut branch serta commit head yang dipakai. Jangan mengklaim fitur dari branch lain sebagai fitur branch penilaian.

Status saat ini: aplikasi e-commerce, autentikasi, RBAC, katalog, keranjang, checkout, upload bukti pembayaran, order admin, laporan, logging keamanan, validasi client dan server, CRUD kategori, REST API, CI, dan Docker sudah ada di `development`. Bukti OPNsense, Suricata, MISP, TheHive, Shuffle, dan log sampai Wazuh belum lengkap di repository. Lihat [keterlacakan kebutuhan](docs/TRACEABILITY.md) dan [indeks konteks](docs/context/README.md).

## Fitur aplikasi

- Pelanggan: daftar, login, Google dan OTP email bila dikonfigurasi, katalog, pencarian, filter, detail produk, keranjang, checkout, pesanan, profil, dan ulasan.
- Admin dan staf: dashboard, produk, kategori, pesanan, ulasan, pengguna sesuai izin, dan laporan transaksi.
- REST API: resource produk, kategori, keranjang, pesanan, profil, dan ringkasan admin. Lihat [docs/API.md](docs/API.md).
- Keamanan: hash kata sandi, CSRF, RBAC, rate limit, upload gambar yang di-encode ulang, header keamanan, dan audit log.

Teknologi: Python (CI memakai 3.13), Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-WTF, PostgreSQL atau SQLite untuk pengembangan, Redis, Gunicorn, Nginx, Docker Compose, dan Wazuh.

## Tim

| Anggota | NIM | Peran RPP | Area repository |
|---|---:|---|---|
| Yudha Pratama | 4332501045 | Ketua Tim dan SOC Engineer | arsitektur, SOC, review, infrastruktur |
| Pedro Juanda Sebayang | 4332501040 | Backend dan Database Admin | backend, database, deployment |
| Ihsan Alfareno | 4332501048 | Network Security dan SOC Analyst | jaringan, keamanan, SOC |
| Ripasha Alvarisi Lirawanda | 4332501054 | System Analyst dan Penetration Tester | analisis, pengujian, keamanan |
| Yosia | 4332501050 | Frontend dan UI/UX Designer | frontend, UI/UX |
| M. Rizki Ramadhani | 4332501036 | DevOps dan Cloud Engineer | Docker, CI/CD, infrastruktur |
| Aditya Nurfauzan | 4332501002 | Quality Assurance dan Dokumentasi | QA, dokumentasi, pengujian |

NIM dan peran mengikuti dokumen RPP. Baris Aditya adalah pengecualian yang perlu dikonfirmasi bila tabel tim resmi kampus berbeda.

## Menjalankan lokal

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env
# isi SECRET_KEY dan kredensial database lokal di .env
flask --app run db upgrade
flask --app run seed-db
python run.py
```

Aplikasi berjalan di `http://127.0.0.1:5000`. Untuk Docker Compose, salin `.env.example` menjadi `.env`, isi nilai wajib, lalu jalankan `docker compose up --build`.

## Test dan kualitas

```bash
pytest -q
ruff check app tests
bandit -r app -ll
pip-audit -r requirements.txt
```

CI GitHub Actions di `.github/workflows/ci.yml` menjalankan test dan memeriksa konfigurasi Docker Compose pada pull request ke `development` dan `main`.

## Dokumentasi

- Konteks proyek: [docs/context/README.md](docs/context/README.md)
- API: [docs/API.md](docs/API.md)
- Arsitektur: [docs/ARSITEKTUR.md](docs/ARSITEKTUR.md)
- Deployment: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
- Keamanan: [docs/KEAMANAN.md](docs/KEAMANAN.md)
- Keterlacakan kebutuhan: [docs/TRACEABILITY.md](docs/TRACEABILITY.md)
- Panduan kontribusi: [CONTRIBUTING.md](CONTRIBUTING.md)

## Batasan bukti SOC

Repository ini memuat aplikasi, konfigurasi, dan dokumentasi. Klaim integrasi SOC hanya boleh dibuat bila ada bukti runtime, misalnya log Wazuh, alert, case, atau hasil uji yang tersimpan. Tanpa bukti itu, statusnya adalah rencana atau konfigurasi, bukan integrasi yang terbukti.
