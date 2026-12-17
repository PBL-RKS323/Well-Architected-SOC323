# Audit s2 SOC Analyst, 17 Desember 2026

Audit read-only lewat SSH. Tidak ada konfigurasi yang diubah.
Ringkasan Inggris: [s2-soc-analyst-audit-2026-12-17.md](s2-soc-analyst-audit-2026-12-17.md)

## Kondisi umum

- Hostname `soc`, Ubuntu 26.04.1 LTS, kernel 7.0.0-48, VMware.
- Zona Z04-Analyst `192.168.40.10/28`, gateway `192.168.40.1`. Tailscale `100.127.35.102`.
- Adapter kedua `ens34` NAT `192.168.104.129/24` masih aktif. Ini jalur di luar zona.
- RAM 5,2 GiB, swap terpakai 1,4 GiB. Disk 67G terpakai 61%.
- Jam belum sinkron. Chrony gagal NTS ke server Ubuntu, kemungkinan NTP keluar terhalang aturan zona.
- 67 paket bisa diupdate. Unattended-upgrades aktif.
- User login hanya `root` dan `s2`. `s2` anggota sudo dan docker.
- Wazuh agent 4.14.1 jalan, tetapi tidak terlihat koneksi ke manager port 1514/1515. s1 offline saat audit, jadi status kirim log belum terbukti.
- Shuffle tidak terinstall di s2. Tidak ada container atau proses Shuffle.

## Layanan Docker

Sembilan container jalan, tidak ada yang privileged.

| Layanan | Versi | Status |
|---|---|---|
| MISP core dan nginx | 3.0.0, image `latest` | healthy |
| MariaDB | 10.11 | healthy, internal |
| Valkey | 7.2 | healthy, internal |
| MISP modules | `latest` | healthy, internal |
| Mail SMTP | 1.1.3 | jalan, internal |
| TheHive | 5.2.16-1 | jalan, port 9000 |
| Cassandra | 4 | jalan, internal, node UN |
| Elasticsearch | 7.17.9 | jalan, internal, cluster yellow |

Port terbuka ke semua interface: 22 SSH, 80 MISP, 443 MISP, 9000 TheHive.
Database, Redis, Cassandra, dan Elasticsearch hanya di jaringan Docker. Itu bagus.

## Temuan tinggi

1. MISP dan TheHive masih HTTP. Port 443 MISP tidak menyajikan sertifikat, handshake gagal. Login dan sesi lewat jaringan tanpa enkripsi.
2. Port 22, 80, 443, 9000 terbuka di semua interface, termasuk adapter NAT `ens34`. UFW mati. Segmentasi zona bisa dilewati lewat NAT.
3. File `~/misp-docker/.env` permission 664, bisa dibaca semua user lokal. Isinya termasuk password admin, encryption key, dan salt. Nilai tidak dicatat di sini.
4. Secret TheHive tertulis plaintext di `~/thehive/docker-compose.yml`, permission 664. Nilai tidak dicatat di sini. Perlu dipindah ke file env permission 600 dan dirotasi.
5. SSH masih menerima password, itu default Ubuntu. X11Forwarding aktif. Hanya satu authorized key terdaftar.
6. Integrasi TheHive ke MISP putus. TheHive menunjuk alamat lama `192.168.99.11`, timeout 120 detik di log. Alamat MISP sekarang `192.168.40.10` atau nama internal.
7. Tidak ada backup terjadwal. Tidak ada cron backup MISP, TheHive, MariaDB, atau Cassandra. Data hanya di Docker volume lokal.

## Temuan sedang

- Image MISP memakai tag `latest`, tidak dipin versi. Update bisa berubah tanpa tercatat.
- Elasticsearch 7.17.9 dari 2023 dan TheHive image sekitar 20 bulan. Sudah tua, perlu rencana update.
- Elasticsearch security mati (`xpack.security.enabled=false`) dan Cassandra `AllowAllAuthenticator`. Aman selama internal, berbahaya kalau port dibuka.
- Cluster Elasticsearch yellow, satu shard belum teralokasi. Wajar untuk single node, tetap dicatat.
- Container `misp-guard` ada di compose tetapi tidak jalan.
- Docker image total sekitar 17 GB, 7,5 GB bisa dibersihkan. Build cache 6,5 GB.
- BASE_URL MISP masih `http://100.127.35.102`, alamat Tailscale, bukan nama zona.

## Yang sudah bagus

- Semua container restart otomatis, tidak privileged, sebagian jalan sebagai user non-root.
- Database dan cache tidak diekspos ke jaringan.
- Private key MISP permission 600.
- MISP core, nginx, database, modules, redis semua healthy.
- Cassandra node Up Normal, TheHive menjawab API status.

## Urutan perbaikan yang disarankan

1. Matikan adapter NAT `ens34` atau batasi port hanya ke Z04 dan Tailscale. Nyalakan UFW.
2. HTTPS untuk MISP dan TheHive, atau akses hanya lewat Tailscale dengan aturan jelas.
3. Permission `.env` dan compose jadi 600, secret TheHive dirotasi.
4. SSH key-only, matikan password dan X11Forwarding.
5. Perbaiki alamat MISP di konfigurasi TheHive, uji integrasi.
6. Backup terjadwal MariaDB, Cassandra, dan volume, simpan di luar VM.
7. Pin versi image, jadwalkan update Elasticsearch dan TheHive.
8. Perbaiki NTP supaya jam sinkron, penting untuk korelasi log SOC.
9. Buktikan Wazuh agent terhubung ke s1 saat s1 hidup.

## Bahan logbook

17 Desember 2026: full audit read-only VM s2 SOC Analyst. MISP 3.0.0 dan TheHive 5.2.16 jalan di Docker, database internal tidak terekspos. Temuan utama: layanan masih HTTP, port terbuka di semua interface termasuk NAT, UFW mati, file secret permission longgar, integrasi TheHive ke MISP menunjuk alamat lama, belum ada backup terjadwal, jam belum sinkron. Wazuh agent jalan tetapi koneksi ke manager belum terbukti karena s1 offline. Shuffle belum terinstall di s2. Tidak ada konfigurasi yang diubah saat audit.
