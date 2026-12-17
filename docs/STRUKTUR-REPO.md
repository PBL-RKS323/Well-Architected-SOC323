# Struktur Repository SOC 323

Repository ini rumah semua pekerjaan PBL Well Architected SOC 323: aplikasi web yang dipantau, infrastruktur dan konfigurasi SOC, dokumentasi, bukti uji, dan laporan. Satu tema satu pull request, tujuan `development`, `main` hanya promosi stabil.

## Hierarki target

```text
.
├── web/          aplikasi e-commerce yang dipantau SOC
├── infra/
│   └── iac/      konfigurasi sebagai kode: rule Wazuh, template, playbook
├── config/       contoh konfigurasi aman tanpa secret
├── docs/         dokumentasi, konteks, arsitektur, runbook
├── scripts/      skrip operasional dan pemeriksaan
├── evidence/     bukti uji UC-01 sampai UC-04 dan hasil verifikasi
├── reports/      ceklis, laporan progres, bahan presentasi
├── tests/        test aplikasi
└── .github/      CI, template issue dan pull request, CODEOWNERS
```

## Pemetaan dari struktur saat ini

| Saat ini | Target | Status |
|---|---|---|
| `app.py`, `controllers/`, `models/`, `routes/`, `forms/`, `helpers/`, `middlewares/`, `templates/`, `static/`, `frontend/`, `seed/`, `migrations/` | `web/` | Belum dipindah. Pemindahan menyentuh impor Python, Dockerfile, docker-compose, dan CI, jadi satu PR khusus dengan test penuh. |
| `infrastructure/wazuh_ecommerce_rules.xml` | `infra/iac/wazuh/wazuh_ecommerce_rules.xml` | Dipindah pada PR struktur ini, referensi diperbarui. |
| `infrastructure/README.md` | `infra/README.md` | Indeks baru dibuat di `infra/`; file lama dipertahankan sampai referensinya habis, tidak dihapus tanpa bukti. |
| `deploy/` | `config/deploy/` atau `infra/iac/deploy/` | Belum dipindah, dirujuk dokumen deployment dan DevOps. |
| `.env.example` | `config/.env.example` | Belum dipindah, dirujuk README dan alur Docker. Isi contoh saja, secret asli tidak pernah masuk repo. |
| `docs/`, `docs/context/` | tetap `docs/` | Sudah rapi, satu topik satu file. |
| `scripts/` | tetap `scripts/` | Sudah sesuai, ditambah indeks. |
| `ceklisttugas.md` | `reports/ceklisttugas.md` | Dipindah pada PR struktur ini, tautan README diperbarui. |
| bukti uji yang tersebar di dokumen | `evidence/` | Folder dan aturan bukti dibuat; isi menyusul per use case, tidak mengarang bukti. |
| `CHANGELOG.md`, `CONTRIBUTING.md`, `README.md` | tetap di root | Konvensi GitHub. |

## Aturan pindah file

1. Pindah dengan `git mv` di checkout lokal bila memungkinkan supaya riwayat terbaca sebagai rename. Lewat connector GitHub, pindah adalah salin lalu hapus, jadi hanya untuk file kecil yang referensinya jelas.
2. Perbarui semua tautan dan referensi path pada PR yang sama.
3. Jangan hapus isi tanpa bukti duplikat. Folder lama yang masih dirujuk dipertahankan sebagai penunjuk sampai referensinya pindah.
4. Jangan commit secret: `.env`, token, password, private key, dan file konfigurasi berisi kredensial tidak masuk repo. Contoh konfigurasi memakai nilai dummy yang jelas.
5. Pemindahan aplikasi web adalah PR tersendiri: sesuaikan impor, `Dockerfile`, `docker-compose.yml`, CI, dan jalankan test penuh sebelum merge.
6. Bukti di `evidence/` harus hasil nyata: waktu WIB, sumber log, rule, alert, tiket, tindakan, hasil akhir. Rencana bukan bukti.
