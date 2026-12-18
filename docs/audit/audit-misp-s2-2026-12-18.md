# Audit MISP s2 — 18 Desember 2026

Waktu: 18 Desember 2026, 14.01–14.12 WIB. Host s2 (Z04-Analyst, 192.168.40.10),
akses SSH key-only. Tidak ada nilai secret di dokumen ini.

## Ringkasan

MISP sehat, tapi masih kosong sebagai threat intelligence: 0 event, 0 attribute,
feed mati, taxonomy dan warninglist belum ada yang aktif. Satu user site admin,
satu organisasi bernama generik `ADMIN`. Perbaikan aman yang bisa langsung
dikerjakan sudah dikerjakan dan terverifikasi di bawah.

## Kondisi terbukti

| Item | Hasil |
|---|---|
| Versi | MISP core 3.0.0, PHP 8.4.28, MariaDB 10.11, Valkey 7.2 |
| Container | core, nginx, db, redis, modules semua `healthy`; mail jalan tanpa healthcheck; guard tidak jalan (profile) |
| Image | `latest` untuk core/nginx/modules, belum dipin; `CORE_TAG=v2.5.50` di `.env` tidak dipakai compose (`CORE_RUNNING_TAG` kosong) |
| BASE_URL | `https://100.127.35.102` (Tailscale). Akses zona `https://192.168.40.10/users/login` 200, tapi root zona redirect ke alamat Tailscale |
| Sertifikat | self-signed, SAN `soc`, `localhost`, IP Tailscale, IP zona, `127.0.0.1`; berlaku sampai 21 Maret 2029 |
| Port publik | 80/443 hanya di IP zona dan Tailscale; DB, Redis, modules, mail hanya internal Docker |
| Worker | default, email, cache, prio, update, scheduler jalan |
| Modul | enrichment, import, export, action aktif ke `misp-modules`; hover mati |
| User/org | 1 user site admin (`ihsan@rks323.local`), 1 org `ADMIN` (local), 6 role bawaan, 1 auth key |
| Data | 0 event, 0 attribute, 0 sighting, 0 sharing group, 0 server sync |
| Feed | 2 feed bawaan (CIRCL OSINT, Botvrij.eu), keduanya `enabled=0`, caching mati |
| Referensi | 185 taxonomy (0 aktif), 232 warninglist (0 aktif), 147 galaxy |
| Job | 36 job, terakhir 18 Des 03.26 UTC, semua selesai; cache/fetch feed 0 karena feed mati |
| Log | 646 baris; 130 `auth_fail` API key pada 14–15 Des, berhenti sesudahnya; 6 login |
| Backup | cron harian 02.30, retensi 7, satu disk. Backup hari ini kelewat karena host baru nyala pagi |
| Host | Ubuntu 26.04.1, disk 60%, RAM 5,7/7,2 GiB, 67 paket bisa update, clock belum sinkron (offset chrony ke r1 sekitar -393 detik) |

## Temuan

### Tinggi

1. `Security.encryption_key` belum valid (configLint: minimal 32 karakter).
   Nilai sensitif di database, misalnya key server remote, tersimpan tidak
   terenkripsi. Perlu key baru dari pemilik, lalu `cake admin reencrypt`.
2. Password database dan Redis terlalu pendek menurut `cake admin
   securityAudit` (DB minimal 17, Redis minimal 32 karakter). Rotasi perlu
   jendela maintenance karena `.env`, MariaDB, dan Redis harus berubah bersama.
3. MISP masih kosong: feed mati, taxonomy/warninglist mati, 0 event.
   Sebagai threat intelligence belum memberi nilai ke SOC.
4. Clock host belum sinkron. Korelasi log MISP, TheHive, dan Wazuh bisa meleset
   beberapa menit. Sumber NTP r1 terjangkau, tapi belum terpilih chrony.

### Sedang

5. BASE_URL menunjuk IP Tailscale. Pengguna zona dan integrasi dari zona
   (misalnya TheHive) ter-redirect keluar zona. Perlu hostname yang resolve
   sama di zona dan Tailscale, atau keputusan alamat utama.
6. Image `latest` belum dipin dan tag di `.env` tidak sinkron dengan yang jalan.
   Update berikutnya bisa berubah tanpa tercatat.
7. Satu user site admin untuk semua. Belum ada user per analis, org tim,
   atau role terbatas. TOTP dan GPG user admin belum terverifikasi aktif.
8. Email: signing dan STARTTLS mati, smarthost kosong. Notifikasi email
   belum bisa diandalkan.
9. PHP session strict mode mati, bit per karakter 4 (rekomendasi minimal 5).
   Ini setting image PHP, perlu override compose yang teruji.
10. Backup satu disk dan cron terlewat saat host mati jam 02.30.
    `SHA256SUMS` hanya mencakup configs dan dump MariaDB, belum tar Cassandra.

### Rendah

11. `misp-guard` tidak jalan, mail tanpa healthcheck.
12. Docker image 17 GB, 7,5 GB reclaimable; build cache 6,5 GB.
13. 67 paket host bisa update.

## Perbaikan dikerjakan 18 Desember 2026

Backup dulu sebelum perubahan: `~/backups/daily-20261218-140252`
(109 MB, dump MariaDB 106 MB), `sha256sum -c` OK, `gzip -t` OK.

1. `Security.force_https` diset `true` lewat `cake admin setSetting`.
   Core direstart, kembali `healthy`. Login zona dan Tailscale 200.
   Cookie sesi terbukti `Secure`, `HttpOnly`, `SameSite=Lax`.
   Catatan: `securityAudit` dari CLI tetap menampilkan error Browser karena
   konteks CLI bukan HTTPS; bukti cookie di atas yang menentukan.
2. Permission `docker-compose.yml` 664 menjadi 644.
   `.env` dan `privkey.pem` tetap 600.
3. `privkey.pem` ditambah ke `.gitignore` lokal misp-docker supaya kunci GPG
   tidak ter-commit tidak sengaja. Sebelumnya file itu untracked.
4. Backup manual hari ini dijalankan dan terverifikasi, menutup cron yang kelewat.

Tidak diubah: password, encryption key, feed, org, user, BASE_URL, clock.
Itu butuh keputusan atau nilai dari pemilik.

## Langkah berikutnya

1. Pemilik set `Security.encryption_key` minimal 32 karakter, jalankan
   `cake admin reencrypt`, verifikasi `configLint` bersih.
2. Rotasi password DB dan Redis di jendela maintenance, backup dulu.
3. Putuskan hostname utama MISP untuk zona dan Tailscale, ubah BASE_URL sekali.
4. Nyalakan feed CIRCL OSINT dengan caching dulu, ukur beban, baru fetch event.
   Aktifkan taxonomy dan warninglist yang dipakai tim, jangan semua sekaligus.
5. Buat org tim dan user per analis dengan role terbatas; site admin hanya admin.
6. Perbaiki sinkronisasi clock host ke r1, verifikasi `NTPSynchronized=yes`.
7. Pin image core/nginx/modules ke tag atau digest yang jalan sekarang.
8. Salin backup keluar host; masukkan tar Cassandra ke `SHA256SUMS`.

## Bahan logbook

18 Desember 2026 14.01–14.12 WIB: full audit MISP di s2 lewat SSH key-only.
Container sehat, MISP 3.0.0, tapi data masih kosong, feed dan referensi mati.
Backup manual terverifikasi, `force_https` diaktifkan dan cookie Secure
terbukti, permission compose diperketat, `privkey.pem` masuk `.gitignore`.
Sisa: encryption key, rotasi password DB/Redis, hostname utama, aktivasi feed,
user per analis, sinkronisasi clock, pin image, backup keluar host.
