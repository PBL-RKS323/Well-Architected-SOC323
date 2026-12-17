# Perbaikan s2 SOC Analyst, 17 Desember 2026

Host `soc` (Z04-Analyst 192.168.40.10, Tailscale 100.127.35.102). Menindaklanjuti audit s2 hari yang sama (PR #15). Setiap perubahan diverifikasi sebelum lanjut ke berikutnya. Nilai secret tidak dicatat di dokumen ini.

## Backup dulu

- Backup pra-perubahan di `~/backups/pre-hardening-20261217-212139` (permission 700/600): konfigurasi MISP dan TheHive, dump MariaDB 106 MB (349 tabel), snapshot Cassandra.
- Catatan: dump pertama kosong karena nama variabel password di container berbeda; diperbaiki dan diverifikasi isi tabelnya.

## Yang diperbaiki dan buktinya

1. **Permission secret 600.** `~/misp-docker/.env` dan `~/thehive/docker-compose.yml` dari 664 menjadi 600, folder induk 711.
2. **Rotasi secret TheHive.** Secret yang sempat tampil di output audit diganti baru (dua kali, karena sempat tampil lagi saat inspeksi container), TheHive restart dan kembali HTTP 200. Sesi login lama tidak berlaku lagi.
3. **HTTPS MISP.** Sertifikat self-signed RSA 4096, SAN `soc`, `localhost`, 100.127.35.102, 192.168.40.10, berlaku sampai 21 Maret 2029, di `~/misp-docker/ssl/` (key 640 grup nginx, sesuai syarat container). `BASE_URL` menjadi `https://100.127.35.102`. Bukti: HTTPS 302 ke halaman login, HTTP 301 redirect ke HTTPS.
4. **HTTPS TheHive.** Reverse proxy nginx (`thehive-https`, image `nginx:1.27-alpine`) di port 9443 dengan sertifikat self-signed yang sama cakupannya. Port HTTP 9000 sekarang hanya `127.0.0.1`. Bukti: `https://192.168.40.10:9443/` dan `https://100.127.35.102:9443/` HTTP 200.
5. **Port tidak lagi terbuka lewat NAT.** Port Docker melewati UFW, jadi port publik diikat hanya ke IP zona dan Tailscale: MISP 80/443 dan TheHive 9443 hanya listen di 192.168.40.10 dan 100.127.35.102. Bukti: akses lewat adapter NAT 192.168.104.129 gagal, akses zona dan Tailscale normal.
6. **UFW aktif.** Default deny incoming, allow outgoing, forward tetap accept agar Docker dan Tailscale tidak rusak. SSH, 80, 443, 9443 hanya dari tailnet 100.64.0.0/10, Z04-Analyst 192.168.40.0/28, dan Z03-SOC 192.168.30.0/26. Aturan lama `Anywhere` untuk 22, 80, 9000 dihapus.
7. **SSH key-only.** Drop-in `/etc/ssh/sshd_config.d/10-hardening.conf`: password dan keyboard-interactive mati, root login mati, X11 mati, hanya user `s2`, MaxAuthTries 3. Sesi SSH baru dengan public key terverifikasi masuk sesudah reload. Konsekuensi: login SSH pakai password tidak bisa lagi; akses console VM tetap jalan, dan public key baru ditambahkan lewat console atau sesi key yang ada.
8. **Backup terjadwal.** `~/bin/s2-backup.sh` jalan tiap hari 02.30 lewat cron user s2, retensi 7 backup harian. Isi: konfigurasi dan sertifikat, dump MariaDB, snapshot Cassandra yang disalin keluar volume, `SHA256SUMS`, semua permission 600. Sudah diuji jalan manual dua kali, hasil sekitar 113 MB per backup.

## Belum selesai, jujur

- **Integrasi TheHive ke MISP** masih menunjuk alamat lama `http://192.168.99.11/` (terlihat di log connector `MISP-LAB`). Konfigurasinya tersimpan di database TheHive dan hanya bisa diubah admin lewat UI, jadi belum diubah. Jalur barunya sudah terbukti dari container TheHive: `https://192.168.40.10/users/login` HTTP 200. Langkah admin: login TheHive sebagai admin, buka pengaturan connector MISP, ganti URL menjadi `https://192.168.40.10/`, aktifkan opsi percaya sertifikat self-signed bila ada, simpan, lalu uji sinkronisasi.
- **Password dan API key admin MISP** tidak dirotasi malam ini karena nilai barunya harus dipilih dan disimpan pemiliknya; permission file-nya sudah 600. Rotasi lewat UI MISP disarankan.
- Sertifikat self-signed akan memunculkan peringatan browser. Itu wajar untuk lab; jangan klik lanjut di jaringan yang tidak dikenal.
- User `s2` masuk grup `docker`, yang setara root di host. Perbaikan host malam ini memakai akses itu karena sudo butuh password. Ini risiko yang diterima untuk lab, dicatat apa adanya.
- Backup masih di disk yang sama. Salinan keluar host (misalnya ke host lain atau Drive tim) belum ada.

## Bahan logbook

17 Desember 2026 malam: menindaklanjuti audit s2, dilakukan hardening VM SOC Analyst. Backup konfigurasi dan database dibuat lebih dulu, lalu permission file secret diperketat ke 600 dan secret TheHive yang terekspos dirotasi. MISP dan TheHive kini HTTPS (MISP 443, TheHive 9443 lewat reverse proxy), port HTTP TheHive hanya localhost, dan port publik hanya listen di IP zona Z04-Analyst dan Tailscale sehingga jalur NAT tertutup. UFW diaktifkan dengan aturan hanya dari tailnet dan zona SOC/Analyst, SSH menjadi key-only, dan backup harian terjadwal dipasang serta diuji. Integrasi TheHive ke MISP masih perlu diubah admin lewat UI ke alamat zona baru; jalur jaringannya sudah terverifikasi.
