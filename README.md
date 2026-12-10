# Well Architected SOC 323

Proyek PBL RKS-323 Politeknik Negeri Batam: aplikasi e-commerce Elektronik Store berbasis Flask dan bukti pendukung SOC. Aplikasi web adalah workload yang dimonitor, bukan bukti bahwa seluruh rantai SOC sudah teruji ujung ke ujung.

## Status branch dan penilaian

- `main`: versi stabil yang dinilai dan di-deploy setelah promosi dari `development`.
- `development`: branch integrasi tim. Pull request fitur dan perbaikan ditujukan ke sini.
- `fix/audit-remediation`: branch perbaikan audit yang sedang direview. Isinya belum menjadi versi resmi sebelum merge ke `development`, lalu promosi `development` ke `main`.
- Branch lama `ExpYudha`, `fix/validasi-klien`, dan `docs/context-md` jangan dipakai untuk pekerjaan baru. Branch tersebut boleh dihapus tim setelah isi yang relevan terverifikasi masuk melalui pull request remediation.
- Demo dan penilaian harus menyebut branch serta commit head yang dipakai. Jangan mengklaim fitur dari branch lain sebagai fitur branch penilaian.

Status jujur saat remediation dibuat: aplikasi e-commerce, autentikasi, RBAC, katalog, keranjang, checkout, upload bukti pembayaran, order admin, laporan, logging keamanan, validasi client dan server, CRUD kategori, REST API, CI, dan Docker ditambahkan atau diperbaiki pada branch remediation dan masih menunggu review serta CI GitHub. Bukti OPNsense, Suricata, MISP, TheHive, Shuffle, dan log sampai Wazuh belum lengkap di repository. Lihat [matriks traceability](docs/TRACEABILITY.md) dan [indeks konteks](docs/context/README.md).

## Fitur aplikasi

- Pelanggan: daftar, login, Google dan OTP email bila dikonfigurasi, katalog, pencarian, filter, detail produk, ulasan, keranjang, checkout, upload bukti bayar, riwayat pesanan, profil, dan alamat.
- Admin dan staf: dashboard, produk, kategori, pesanan, ulasan, pengguna sesuai izin, dan laporan transaksi untuk admin.
- REST API: resource produk, kategori, keranjang, pesanan, profil, dan ringkasan admin. Lihat [docs/API.md](docs/API.md).
- Keamanan: hash kata sandi, CSRF, RBAC, rate limit, upload gambar yang di-encode ulang, header keamanan, dan log audit untuk Wazuh.

Teknologi: Python 3.11 atau 3.12, Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-WTF, PostgreSQL atau SQLite lokal, Jinja2, Tailwind CSS, dan pytest.

## Tim

| Anggota | NIM | Peran RPP | Area repository |
|---|---:|---|---|
| Yudha Pratama | 4332501045 | Ketua Tim dan SOC Engineer | arsitektur, SOC, review, infrastruktur |
| Pedro Juanda Sebayang | 4332501040 | Backend dan Database Admin | backend, database, deployment |
| Ihsan Alfareno | 4332501048 | Network Security dan SOC Analyst | jaringan, keamanan, SOC |
| Ripasha Alvarisi Lirawanda | 4332501054 | System Analyst dan Penetration Tester | analisis, pengujian, keamanan |
| Intan Sri Diana | 4332501057 | Frontend dan DMZ Admin | frontend, UI, DMZ |

## Cara menjalankan lokal

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
```

Isi `SECRET_KEY` dan `DATABASE_URL` di `.env`. Jangan commit `.env`.

```bash
.venv/bin/flask db upgrade
.venv/bin/flask seed-admin
.venv/bin/flask seed-katalog
.venv/bin/flask run
```

Pengujian:

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
```

Docker lokal dan prosedur backup ada di [docs/DEVOPS.md](docs/DEVOPS.md). Instalasi rinci ada di [docs/INSTALASI.md](docs/INSTALASI.md).

## Alur kerja Git

Baca [CONTRIBUTING.md](CONTRIBUTING.md). Ringkasnya: issue, branch dari `development`, commit kecil, pull request ke `development`, review dan CI hijau, merge ke `development`, lalu pull request promosi `development` ke `main`. Jangan push langsung ke `main` atau `development`.

## Dokumentasi

| Dokumen | Isi |
|---|---|
| [docs/context/README.md](docs/context/README.md) | Indeks konteks umum, RPP, implementasi mata kuliah, dan OPNsense |
| [docs/TRACEABILITY.md](docs/TRACEABILITY.md) | Requirement, implementasi, test, dan status bukti |
| [docs/API.md](docs/API.md) | REST API |
| [docs/DEVOPS.md](docs/DEVOPS.md) | CI, Docker, backup, restore, rollback |
| [docs/KEAMANAN.md](docs/KEAMANAN.md) | Kontrol keamanan dan format log |
| [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) | Threat model ringkas |
| [infrastructure/README.md](infrastructure/README.md) | Indeks bukti SOC dan status yang belum terbukti |
| [CHANGELOG.md](CHANGELOG.md) | Riwayat perubahan |

Lisensi belum ditentukan tim. Repository dipakai untuk keperluan akademik PBL sampai tim menetapkan lisensi atau batas penggunaan lain.
