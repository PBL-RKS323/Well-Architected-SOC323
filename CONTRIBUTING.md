# Panduan Kontribusi

## Alur resmi

1. Buat atau pilih issue dengan masalah, hasil yang diharapkan, dan cara verifikasi.
2. Ambil `development` terbaru, lalu buat branch pendek dari sana.
3. Kerjakan perubahan kecil yang satu tujuan. Tambahkan atau perbarui test.
4. Jalankan test dan scan yang relevan.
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

Branch kerja ditargetkan selesai dalam 7 hari. Branch yang lebih lama harus diperbarui dari `development`, dipecah, atau ditutup dengan alasan di issue.

## Commit

Gunakan conventional commit, contoh `fix(auth): tolak penautan Google belum terverifikasi`. Satu commit satu tujuan. Badan commit menjelaskan alasan dan verifikasi bila perubahan tidak trivial. Jangan mencampur format massal, fitur, dan dokumentasi status dalam satu commit.

## Definition of done

- Requirement dan batas perubahan jelas.
- Code mengikuti pola existing dan tidak menambah secret, data produksi, atau file lokal.
- Test baru atau test regresi tersedia untuk perilaku yang berubah.
- `pytest`, lint, Bandit, pip-audit, dan secret scan relevan lulus atau pengecualian dicatat dengan alasan dan tanggal.
- Dokumentasi, changelog, dan traceability diperbarui bila status berubah.
- Pull request menyebut risiko, migrasi, rollback, dan hal yang belum terverifikasi.
- Tidak ada klaim selesai, aman, atau teruji tanpa branch, commit, perintah, dan hasil yang bisa diperiksa.

## Aturan merge dan branch protection

Admin repository perlu mengaktifkan branch protection untuk `development` dan `main`: wajib pull request, wajib review, wajib status check CI, larang force push, dan larang penghapusan branch resmi. Status pengaturan ini harus diverifikasi di GitHub Settings. Dokumen ini tidak membuktikan pengaturan tersebut sudah aktif.

Merge memakai merge commit atau squash sesuai keputusan reviewer, tetapi pesan akhir harus tetap menjelaskan tujuan perubahan. Jangan rewrite history branch bersama.

## Secret dan data

Jangan commit `.env`, password, token, API key, private key, cookie, OTP, database, dump, log, backup, atau bukti bayar. Gunakan environment variable dan `.env.example` tanpa nilai rahasia. Secret yang pernah masuk history harus dirotasi dan dilaporkan, bukan hanya dihapus dari file terbaru.

## Changelog

Perubahan yang terlihat pengguna, keamanan, API, deployment, atau proses dicatat di `CHANGELOG.md` pada bagian Unreleased sampai versi dirilis.
