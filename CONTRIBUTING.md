# Panduan Kontribusi

## Alur resmi

1. Buat atau pilih issue dengan masalah, hasil yang diharapkan, dan cara verifikasi.
2. Ambil `development` terbaru, lalu buat branch pendek dari sana.
3. Kerjakan perubahan kecil yang satu tujuan. Tambahkan atau perbarui test.
4. Jalankan test dan pemeriksaan keamanan yang relevan.
5. Buka pull request ke `development`. Isi template secara lengkap.
6. Reviewer memeriksa code, bukti test, risiko, dan dokumentasi. Penulis tidak merge pull request sendiri tanpa review tim, kecuali keadaan darurat yang dicatat di pull request.
7. Setelah CI hijau dan review selesai, merge ke `development`.
8. Promosi ke `main` hanya melalui pull request `development` ke `main` setelah demo atau penilaian memakai commit yang sama.
9. Hapus branch kerja setelah merge dan setelah isi pentingnya terverifikasi masuk. Branch lama tidak dihapus sebelum verifikasi itu.

## Penamaan branch

Gunakan huruf lowercase dan tanda hubung:

- `feat/nama-fitur`
- `fix/nama-bug`
- `docs/nama-dokumen`
- `test/nama-pengujian`
- `chore/nama-perawatan`

Branch kerja ditargetkan selesai dalam 7 hari. Branch yang lebih lama harus diperbarui dari `development` dan dijelaskan alasannya di pull request.

## Commit

Gunakan conventional commit, contoh `fix(auth): tolak penautan Google belum terverifikasi`. Satu commit satu perubahan logis. Jangan gabungkan perubahan aplikasi, format massal, dan dokumentasi besar dalam satu commit.

## Syarat selesai

- Kebutuhan dan batas perubahan jelas.
- Code mengikuti pola yang sudah ada dan tidak menambah secret, data produksi, atau file lokal.
- Test baru atau test regresi tersedia untuk perilaku yang berubah.
- `pytest`, lint, Bandit, pip-audit, dan pemeriksaan secret yang relevan lulus atau pengecualian dicatat dengan alasan.
- Dokumentasi, changelog, dan keterlacakan kebutuhan diperbarui bila status berubah.
- Pull request menyebut risiko, migrasi, cara membatalkan perubahan, dan hal yang belum terverifikasi.
- Tidak ada klaim selesai, aman, atau teruji tanpa branch, commit, perintah, dan hasil yang bisa diperiksa.

## Aturan merge dan branch protection

Admin repository perlu mengaktifkan branch protection untuk `development` dan `main`: wajib pull request, wajib status check CI, wajib percakapan selesai, larang force push, dan larang hapus branch. Aturan approval jangan sampai mengunci satu-satunya maintainer.

Merge memakai merge commit atau squash sesuai keputusan reviewer, tetapi pesan akhir harus tetap menjelaskan perubahan dan pull request sumber.

## Changelog

Perbarui `CHANGELOG.md` untuk perubahan yang terlihat pengguna, perubahan keamanan, migrasi, atau perubahan cara menjalankan aplikasi. Tulis singkat: apa berubah, dampaknya, dan cara verifikasi.

## Secret dan data

Jangan commit `.env`, password, token, API key, private key, cookie, OTP, database, dump, log, backup, atau screenshot berisi data sensitif. Gunakan `.env.example` dengan nilai kosong atau contoh aman. Jika secret terlanjur masuk, laporkan ke ketua tim, rotasi secret, dan bersihkan histori sesuai prosedur keamanan.
