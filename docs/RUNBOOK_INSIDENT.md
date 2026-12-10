# Runbook insiden ringkas

1. Catat waktu ISO 8601 WIB, pelapor, gejala, dan dampak. Jangan menghapus log.
2. Batasi dampak: nonaktifkan akun terdampak, cabut sesi dengan rotasi secret bila perlu, atau hentikan layanan bila data berisiko.
3. Simpan salinan log keamanan, log reverse proxy, dan status deployment. Jangan menaruh secret di tiket.
4. Tentukan cakupan: akun, pesanan, file upload, dan waktu kejadian.
5. Perbaiki akar masalah di branch terpisah, jalankan test dan scan, lalu review sebelum deploy.
6. Rotasi kredensial yang mungkin bocor di sistem pemiliknya. Jangan mengirim nilai baru lewat chat atau repository.
7. Pulihkan layanan, pantau login gagal, error 5xx, dan health endpoint.
8. Tulis kronologi, bukti, keputusan, dan tindak lanjut. Tandai hal yang belum terbukti dengan jelas.
