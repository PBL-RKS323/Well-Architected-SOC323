# Ceklis Web E-commerce

**Kode PBL:** RKS-323 (Well-Architected-SOC323)  
**Tema E-commerce:** Elektronik Store (e-shop) - Platform E-Commerce Terintegrasi Wazuh SIEM SOC

---

## Daftar Anggota
| NIM | Nama | Peran |
|---|---|---|
| 4332501048 | Ihsan Alfareno | Network Security dan SOC Analyst |
| 4332501057 | Intan Sri Diana | Frontend dan DMZ Admin |
| 4332501040 | Pedro Juanda Sebayang | Backend dan Database Admin |
| 4332501054 | Ripasha Alvarisi Lirawanda | System Analyst dan Penetration Tester |
| 4332501045 | Yudha Pratama | Ketua Tim dan SOC Engineer |

---

## Aturan pengisian

- Ceklis ini adalah catatan status tim, bukan bukti persetujuan dosen.
- Paraf, nilai, dan persetujuan dosen tidak dicatat di file ini.
- Catatan harus menyebut branch, commit, file, test, atau bukti lain. Hindari klaim selesai tanpa bukti.
- Perbaikan audit sudah masuk `development` melalui PR #2. Workflow CI sudah masuk `development` melalui PR #3 dan CI hijau.

## Ceklis progres

- [x] **FR-001: Autentikasi dan Otorisasi** — Login, register, logout, Google OAuth, OTP email, RBAC admin/staff/customer.
  - [x] Login/Register/Logout
  - [x] RBAC (Role-Based Access Control)
  - [x] Fitur tambahan (Google OAuth, OTP email, reset password)
  - **Catatan:** Di `development` (PR #2), `app/auth/routes.py`, `app/models.py`, `app/utils.py`, dan template auth; test auth/RBAC ada di `tests/`.

- [x] **FR-002: Manajemen Produk dan Katalog** — CRUD produk, kategori, pencarian, filter, sorting, detail produk.
  - [x] CRUD Produk (Create, Read, Update, Delete)
  - [x] Katalog Produk
  - [x] Pencarian dan Filter
  - **Catatan:** Di `development` (PR #2), `app/main/routes.py`, `app/admin/routes.py`, `app/api/routes.py`, dan CRUD kategori; test produk/katalog ada di `tests/`.

- [x] **FR-003: Keranjang Belanja** — Tambah, ubah jumlah, hapus item, subtotal, checkout.
  - [x] Tambah ke Keranjang
  - [x] Update Jumlah
  - [x] Hapus Item
  - **Catatan:** Di `development` (PR #2), `app/main/routes.py`, `app/api/routes.py`, dan template keranjang; test keranjang ada di `tests/`.

- [x] **FR-004: Checkout dan Pemesanan** — Checkout, alamat, metode pembayaran, upload bukti, order tracking.
  - [x] Proses Checkout
  - [x] Upload Bukti Pembayaran
  - [x] Status Pesanan
  - **Catatan:** Di `development` (PR #2), checkout, upload bukti, riwayat pesanan, dan status pesanan; test checkout/pesanan ada di `tests/`.

- [x] **FR-005: Dashboard Admin** — Statistik, manajemen produk, pesanan, ulasan, laporan.
  - [x] Statistik Dashboard
  - [x] Manajemen Produk dan Pesanan
  - [x] Laporan Transaksi
  - **Catatan:** Di `development` (PR #2), `app/admin/routes.py` dan template admin; test admin/laporan ada di `tests/`.

- [x] **FR-006: Profil Pengguna** — Edit profil, ganti password, alamat, riwayat pesanan.
  - [x] Edit Profil
  - [x] Riwayat Pesanan
  - **Catatan:** Di `development` (PR #2), profil, alamat, ganti password, dan riwayat pesanan; test profil ada di `tests/`.

- [x] **FR-007: Ulasan dan Rating** — Beri ulasan, rating bintang, moderasi admin.
  - [x] Beri Ulasan
  - [x] Moderasi Admin
  - **Catatan:** Di `development` (PR #2), ulasan pelanggan dan moderasi admin; test ulasan ada di `tests/`.

- [x] **FR-008: Keamanan Aplikasi** — Hash password, CSRF, XSS, SQL injection, rate limiting.
  - [x] Hash Password
  - [x] CSRF Protection
  - [x] Rate Limiting
  - **Catatan:** Di `development` (PR #2), CSRF, rate limit, header keamanan, validasi upload, dan audit log; test keamanan ada di `tests/`.

- [x] **FR-009: Logging Keamanan** — Log login, gagal login, akses admin, perubahan data.
  - [x] Log Login/Logout
  - [x] Log Akses Admin
  - **Catatan:** Di `development` (PR #2), `app/security_logging.py` dan pemanggilan audit log pada aksi sensitif; pengiriman log ke Wazuh belum terbukti di repository.

- [x] **FR-010: Validasi Input** — Validasi client-side dan server-side, sanitasi input.
  - [x] Validasi Server-side
  - [x] Validasi Client-side
  - **Catatan:** Di `development` (PR #2), validasi form server-side dan JavaScript client-side; test validasi ada di `tests/`.

- [ ] **FR-011: Testing dan Deployment** — Unit testing, integration testing, deployment live.
  - [x] Unit Testing
  - [ ] Deployment Live
  - **Catatan:** Di `development` (PR #2 dan PR #3), test otomatis ada di `tests/` dan CI menjalankan pytest serta memeriksa konfigurasi Docker Compose. Deployment runtime, PostgreSQL, Wazuh, dan lab SOC belum terbukti dari repository ini.
