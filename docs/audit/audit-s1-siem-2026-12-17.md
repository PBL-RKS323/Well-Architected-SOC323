# Audit dan Perbaikan s1 SIEM, 17 Desember 2026

Host `soc`, Ubuntu 26.04.1 LTS, zona Z03-SOC `192.168.30.10/26`, Tailscale `100.99.37.48`. RAM 5,2 GiB, disk 57%, jam sinkron Asia/Jakarta.

## Layanan

- Wazuh manager, indexer, dashboard 4.14.9-1 dan Filebeat 7.10.2-2: semua active. Dashboard HTTPS 443 balas 302 login, indexer 9200 hanya localhost.
- Docker: Shuffle frontend, backend, security, OpenSearch 3.2.0, Orborus jalan. Tenzir node jalan, tujuan belum tercatat.
- Agent terdaftar 6: rks323.soc323.local, SOC-DC, ubuntuserver, SOC-CLIENT-01, dc-vlan50, client-vlan20. Yang terhubung saat audit hanya DC. Nama lama dan baru tumpang tindih, perlu dibersihkan tim.
- Integrasi Wazuh ke Shuffle ada, level 10, format JSON. Aturan lokal `local_rules.xml` dan decoder lokal ada. Syslog UDP 514 hanya dari OPNsense. Enrollment authd tanpa password, ssl_verify_host mati.

## Temuan tinggi, sudah diperbaiki

1. UFW mati dan semua port listen semua interface termasuk adapter NAT, segmentasi zona bisa dilewati. Shuffle HTTP 3001/3002, backend 5001, OpenSearch 9201 terbuka.
2. `.env` Shuffle permission 755, terbaca semua user.
3. SSH password authentication dan X11Forwarding hidup.
4. Tidak ada backup terjadwal.
5. Alamat lama `192.168.99.10` di BASE_URL Shuffle.

## Perbaikan terbukti

- Backup sebelum ubah di `~/backups/pre-hardening-*`, permission 700/600.
- `.env` jadi 600, compose 640.
- Port Shuffle: HTTPS 3443 hanya IP zona dan Tailscale, HTTP 3001, security 3002/3444, backend 5001, OpenSearch 9201 hanya localhost. Jalur NAT terbukti tertutup, HTTPS zona balas 200.
- BASE_URL diganti IP zona.
- SSH key-only, root dan password dan X11 mati, hanya user s1. Sesi key baru terverifikasi.
- UFW aktif default deny. SSH, dashboard, Shuffle hanya tailnet, Z03, Z04. Agent 1514/1515 hanya tujuh zona dan tailnet. API 55000 tailnet dan Z04. Syslog 514 hanya OPNsense.
- Backup harian 02:30, retensi 7 hari, konfigurasi Wazuh dan Shuffle, diuji manual.
- Sesudah perbaikan: semua layanan Wazuh active, dashboard 302, Shuffle 200, agent DC tetap terhubung 1514.

## Belum selesai

- 23 paket bisa update, belum diupgrade.
- Image Shuffle tag `latest` belum dipin, banyak container exited sisa workflow.
- Agent client dan s2 belum terhubung, duplikat agent belum dibersihkan.
- Backup masih satu disk.
- User s1 di grup docker setara root, dicatat.
- Integrasi TheHive dan Telegram lewat workflow Shuffle belum diuji ujung ke ujung.

## Bahan logbook

17 Desember 2026: full audit s1 SIEM, Wazuh dan Shuffle sehat. Temuan tinggi UFW mati, port terbuka lewat NAT, `.env` longgar, SSH password, tanpa backup. Semua diperbaiki dan terverifikasi, dokumentasi masuk repo. Sisa: update paket, pin image, agent client dan s2, uji workflow TheHive dan Telegram.
