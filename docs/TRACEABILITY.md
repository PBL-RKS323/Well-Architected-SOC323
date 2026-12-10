# Matriks Traceability PBL

Status pada branch `fix/audit-remediation` saat pull request dibuat. Status berubah hanya setelah merge dan verifikasi pada branch tujuan.

| Requirement | Implementasi | Test atau bukti | Status |
|---|---|---|---|
| E-commerce Flask, Tailwind, SQLAlchemy, blueprint, OOP, migration | `app.py`, `routes/`, `controllers/`, `models/`, `migrations/`, `templates/` | test suite dan smoke lokal | Terimplementasi, menunggu review remediation |
| Register, login, session, password hashing | `controllers/auth_controller.py`, `models/user.py`, `helpers/sesi.py` | `tests/test_auth.py`, `tests/test_otp_google.py` | Terimplementasi |
| Dashboard user dan admin | `controllers/akun_controller.py`, `controllers/admin_controller.py` | test akun dan RBAC | Terimplementasi |
| Manajemen produk dan kategori | `controllers/produk_controller.py`, `controllers/kategori_controller.py`, `models/kategori.py` | test admin produk dan kategori | Diperbaiki pada remediation |
| Katalog, detail, search, filter, pagination | `controllers/toko_controller.py` | test toko dan detail produk | Terimplementasi |
| Keranjang, checkout, upload bukti, order admin, laporan | `controllers/keranjang_controller.py`, `controllers/pesanan_controller.py`, `controllers/admin_pesanan_controller.py`, `controllers/admin_laporan_controller.py` | test keranjang, pesanan, laporan | Terimplementasi |
| Validasi client dan server | `forms/`, `static/js/app.js` | test form dan pemeriksaan manual browser masih perlu dicatat | Diintegrasikan pada remediation |
| Logging timestamp, user, activity, status | `helpers/security_logger.py` | test logging dan parser | Diperbaiki pada remediation, rantai ke Wazuh belum terverifikasi ujung ke ujung |
| REST API Output PBL 2 | `routes/api.py`, `controllers/api_controller.py`, `docs/API.md` | `tests/test_api.py` | Ditambahkan pada remediation |
| CI test, lint, SAST, SCA, secret scan, Docker build | `.github/workflows/ci.yml` | hasil GitHub Actions pada pull request | Ditambahkan, menunggu CI pertama |
| Docker dan Compose | `Dockerfile`, `docker-compose.yml` | build lokal atau CI | Ditambahkan, runtime produksi belum terverifikasi |
| Backup, restore, smoke, rollback | `scripts/`, `docs/DEVOPS.md` | uji lokal database sementara | Ditambahkan, restore server belum terverifikasi |
| SOC Wazuh, Suricata, MISP, TheHive, Shuffle | `infrastructure/`, `docs/context/04-context-opnsense.md` | indeks dan status bukti | Belum lengkap, jangan diklaim selesai |
| Branch dan review | `CONTRIBUTING.md`, template GitHub, CODEOWNERS | pull request remediation | Proses diperbaiki, branch protection perlu diverifikasi admin |
