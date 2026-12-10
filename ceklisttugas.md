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

- Ceklis ini catatan status tim, bukan bukti persetujuan dosen.
- Paraf, nilai, dan persetujuan dosen tidak dicatat di file ini.
- Catatan harus menyebut branch, file, test, atau bukti lain.
- Perbaikan audit sudah masuk `development` melalui PR #2. CI sudah aktif melalui PR #3.

## Ceklis progres

- [x] **FR-001: Registrasi Akun** — User dapat membuat akun baru dengan email, username, dan password.
  - [x] Form Registrasi
  - [x] Validasi Input
  - [x] Enkripsi Password
  - **Catatan:** Di `development` (PR #2), `app/auth/forms.py`, `app/auth/routes.py`, `app/models.py`, `tests/test_auth.py`.

- [x] **FR-002: Login dan Logout** — User dapat login, logout, session management, dan reset password.
  - [x] Form Login
  - [x] Session Management
  - [x] Reset Password
  - **Catatan:** Di `development` (PR #2), Flask-Login, OTP email, Google OAuth opsional, reset password, `tests/test_auth.py`, `tests/test_google_oauth.py`.

- [x] **FR-003: Manajemen Produk** — Admin dapat CRUD produk dengan upload gambar, kategori, stok, harga, dan pencarian.
  - [x] CRUD Produk
  - [x] Upload Gambar
  - [x] Pencarian dan Filter
  - **Catatan:** Di `development` (PR #2), `app/admin/routes.py`, CRUD kategori, upload gambar aman, `tests/test_admin_products.py`, `tests/test_categories.py`.

- [x] **FR-004: Katalog dan Detail Produk** — User dapat melihat katalog, detail produk, pencarian, filter kategori, dan sorting harga.
  - [x] Halaman Katalog
  - [x] Detail Produk
  - [x] Pencarian dan Filter
  - **Catatan:** Di `development` (PR #2), `app/main/routes.py`, template katalog dan detail, `tests/test_catalog.py`.

- [x] **FR-005: Keranjang Belanja** — User dapat menambah, mengubah jumlah, dan menghapus produk dari keranjang.
  - [x] Tambah ke Keranjang
  - [x] Ubah Jumlah
  - [x] Hapus Item
  - **Catatan:** Di `development` (PR #2), keranjang web dan REST API, `tests/test_cart_checkout.py`, `tests/test_api.py`.

- [x] **FR-006: Checkout dan Pemesanan** — User dapat checkout, memilih metode pembayaran, upload bukti, dan melihat status pesanan.
  - [x] Proses Checkout
  - [x] Upload Bukti Pembayaran
  - [x] Riwayat Pesanan
  - **Catatan:** Di `development` (PR #2), checkout, upload bukti pembayaran, riwayat dan detail pesanan, `tests/test_cart_checkout.py`.

- [x] **FR-007: Dashboard Admin** — Admin dapat melihat statistik, mengelola pesanan, produk, pengguna, ulasan, dan laporan.
  - [x] Statistik Dashboard
  - [x] Manajemen Pesanan
  - [x] Laporan Transaksi
  - **Catatan:** Di `development` (PR #2), `app/admin/routes.py`, template admin, `tests/test_admin_orders.py`, `tests/test_reports.py`.

- [x] **FR-008: Profil Pengguna** — User dapat mengedit profil, mengganti password, dan melihat riwayat pesanan.
  - [x] Edit Profil
  - [x] Ganti Password
  - [x] Riwayat Pesanan
  - **Catatan:** Di `development` (PR #2), `app/main/routes.py`, template profil, `tests/test_profile.py`.

- [x] **FR-009: Ulasan dan Rating** — User dapat memberi ulasan dan rating, admin dapat memoderasi ulasan.
  - [x] Beri Ulasan
  - [x] Rating Bintang
  - [x] Moderasi Admin
  - **Catatan:** Di `development` (PR #2), ulasan produk dan moderasi admin, `tests/test_reviews.py`.

- [x] **FR-010: Keamanan Aplikasi** — Hash password, CSRF, XSS, SQL injection, rate limiting, dan validasi input.
  - [x] Hash Password
  - [x] CSRF Protection
  - [x] Rate Limiting
  - **Catatan:** Di `development` (PR #2), CSRF, rate limit, header keamanan, validasi upload, audit log, `tests/test_security.py`.

- [ ] **FR-011: Testing dan Deployment** — Unit testing, integration testing, deployment.
  - [x] Unit Testing
  - [ ] Deployment Live
  - **Catatan:** Test ada di `tests/` dan CI hijau pada PR #3. Konfigurasi Docker Compose ada. Deployment runtime, PostgreSQL, Wazuh, dan lab SOC belum terbukti dari repository ini.
