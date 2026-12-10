# DevOps

## CI
Template workflow ada di `docs/github-actions-ci.yml.example` dan harus disalin admin ke `.github/workflows/ci.yml` karena integrasi GitHub saat ini tidak punya izin menulis workflow. Setelah disalin, GitHub Actions berjalan pada pull request dan push ke `development` atau `main`. Job memakai Python 3.11 dan 3.12, cache pip, lint Ruff `E9,F`, pytest, Bandit level medium ke atas, pip-audit, gitleaks, Docker build, dan artifact laporan. CI tidak melakukan deploy produksi otomatis.

## Docker lokal
Isi variabel wajib di shell atau file `.env` lokal yang tidak di-commit: `SECRET_KEY`, `POSTGRES_DB`, `POSTGRES_USER`, dan `POSTGRES_PASSWORD`. Lalu jalankan `docker compose up --build`. Aplikasi hanya bind ke `127.0.0.1:8000`. Migrasi dijalankan operator dengan `docker compose exec app flask db upgrade` setelah database siap.

## Health
`GET /healthz` untuk liveness. `GET /readyz` memeriksa koneksi database dan mengembalikan 503 generik bila belum siap.

## Backup, restore, smoke, rollback
- `scripts/backup.sh` memakai `pg_dump` bila `DATABASE_URL` tersedia, atau menyalin `SQLITE_FILE`.
- `scripts/restore.sh <file>` memulihkan backup yang dipilih operator.
- `BASE_URL=http://127.0.0.1:8000 scripts/smoke.sh` memeriksa health, readiness, dan API produk.
- `scripts/rollback.sh <commit-atau-tag>` memverifikasi target dan mencetak langkah operator. Script tidak menghapus branch dan tidak rewrite history.

## Deployment manual terkontrol
Template systemd, timer pembatalan pesanan, logrotate, dan Nginx HTTPS ada di folder `deploy/`. User layanan khusus `elektronik-store` harus dibuat operator. Deploy produksi tetap manual setelah review, backup, migrasi, dan smoke test.
