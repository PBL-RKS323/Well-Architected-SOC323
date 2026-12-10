# Threat model ringkas

Aset utama: akun dan sesi, data pesanan dan alamat, bukti pembayaran, katalog, log keamanan, dan kredensial deployment.

| Ancaman | Kontrol saat ini | Sisa risiko |
|---|---|---|
| Brute force dan credential stuffing | Lockout akun, rate limit per IP, OTP panel opsional | Rate limit in-memory tidak dibagi antarworker |
| Account pre-hijacking Google | Akun lama belum terverifikasi tidak disambungkan; kata sandi lama dicabut saat penyambungan pertama | Pengguna harus memakai reset kata sandi bila ingin login kata sandi lagi |
| Pengambilalihan lewat ganti email | Kata sandi saat ini dan OTP ke email baru | Keamanan bergantung pada kotak email |
| Upload polyglot dan EXIF | Validasi magic byte, batas ukuran/piksel, encode ulang | Format selain JPEG/PNG ditolak |
| SQL injection, XSS, CSRF, IDOR | ORM parameter binding, autoescape, CSRF, cek role dan ownership | Perlu test regresi pada setiap fitur baru |
| Kebocoran secret | `.gitignore`, secret scan CI, larangan commit `.env` | Secret yang pernah bocor wajib dirotasi di luar repo |
| Penyalahgunaan API | Session auth, CSRF mutasi, role dan ownership, validasi | Belum ada token API terpisah dan rate limit khusus API |
| Gangguan layanan | Batas request, pagination, health endpoint | Belum ada WAF, autoscaling, dan monitoring produksi terbukti |

Batas kepercayaan: browser pengguna, aplikasi Flask, database, penyedia email/Google, reverse proxy, dan jaringan lab SOC. Log keamanan tidak boleh memuat kata sandi, OTP, token, atau bukti pembayaran.
