# Audit dan Perbaikan OPNsense, 17 Desember 2026

[English version](opnsense-audit-fix-2026-12-17.md)

OPNsense r1 adalah gateway tujuh zona subnet Z01-DMZ sampai Z07-DB-Backup. Audit dilakukan dari GUI dan CLI, read-only dulu, lalu perbaikan satu per satu dengan backup config dan verifikasi tiap langkah.

## Temuan awal

- GUI masih HTTP dan listen di semua interface.
- SSH root masih menerima password, listen di semua interface.
- Enam paket rentan: unbound, python313, krb5, zstd, sqlite3, strongswan.
- Aturan Client ke DC semua port, menutupi aturan AD spesifik di bawahnya.
- Aturan Tailscale ke zona DC semua port untuk seluruh tailnet.
- Aturan web tiap zona ke tujuan mana pun port 80/443, termasuk antar zona dan ke firewall.
- Suricata hanya memantau WAN, DMZ, Client, dan Tailscale. Rules terakhir diperbarui 8 November 2026, cron update mati.
- Nama interface masih VLAN 10 sampai 70, padahal ini zona subnet, bukan VLAN 802.1Q.

## Perbaikan

1. Nama interface diganti Z01-DMZ, Z02-Client, Z03-SOC, Z04-Analyst, Z05-DC, Z06-DB-Primary, Z07-DB-Backup. Subnet, aturan, dan NAT tidak berubah. Tujuh gateway terverifikasi hidup.
2. GUI sekarang HTTPS only dengan sertifikat yang ada, listen hanya di Z07-DB-Backup, Tailscale, dan localhost. Listener HTTP mati.
3. SSH sekarang key-only. PasswordAuthentication mati, PubkeyAuthentication hidup, listen hanya di Z07-DB-Backup, Tailscale, dan localhost. Public key Ed25519 Connor terdaftar, private key tidak dibagikan.
4. Aturan Client ke DC semua port dimatikan. Yang hidup hanya port Active Directory ke HOST_DC: 53, 88, 123, 135, 137-139, 389, 445, 464, 636, 3268, 3269, 49152-65535.
5. Aturan Tailscale ke zona DC semua port dimatikan. Yang hidup hanya port Active Directory ke HOST_DC.
6. Aturan web tiap zona dan Tailscale sekarang hanya ke tujuan publik. Alias PRIVATE_NETS berisi 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16, 100.64.0.0/10, aturan memakai invert, jadi web antar zona dan ke firewall tidak lagi lolos lewat aturan ini. Aturan spesifik internal seperti Wazuh dan MISP/TheHive tetap hidup.
7. Suricata memantau semua interface zona, WAN, dan Tailscale. Cron update rules harian jam 00.00 UTC diaktifkan. Rules diperbarui 17 Desember 2026.
8. Firmware: update paket penuh 26.7.11p2 tersedia, 117 paket. Download mirror sangat lambat dan fetch openssl35 gagal dua kali, jadi enam paket rentan belum terupdate saat dokumen ini ditulis. Upgrade terarah 18 paket sudah dicoba, cache paket lain sudah terdownload, tinggal openssl35. Jadwalkan update saat jaringan stabil, lalu verifikasi pkg audit bersih.

## Insiden permitrootlogin

Saat mematikan password SSH, opsi permitrootlogin ikut dihapus. Di OPNsense opsi itu adalah izin root login secara keseluruhan, bukan hanya password. Akibatnya SSH root terkunci, termasuk public key. GUI dan console tetap utuh. Pemulihan dilakukan lewat GUI: Root Login diaktifkan lagi, Password Authentication tetap mati. Konfigurasi benar adalah permitrootlogin hidup dan passwordauth mati, sehingga root hanya bisa masuk dengan public key. Sesudah pemulihan, SSH key-only terverifikasi dari sesi baru.

Pelajaran: ubah satu opsi, verifikasi dari sesi baru, jangan tutup sesi lama sebelum sesi baru terbukti masuk. Backup config sebelum hardening tersimpan di r1.

## Bahan logbook

17 Desember 2026: audit OPNsense GUI dan CLI, ganti nama interface jadi zona subnet, GUI HTTPS only, SSH key-only Ed25519, persempit aturan Client ke DC, Tailscale ke DC, dan web antar zona, Suricata semua interface plus cron update rules, update paket rentan. Insiden permitrootlogin dan pemulihannya dicatat apa adanya.

## Sisa risiko

- OpenVPN masih jalan berdampingan dengan Tailscale. Putuskan satu jalur atau pertahankan dua-duanya dengan alasan jelas.
- Bastion di DMZ masih boleh ke zona DC, DB primary, dan DB backup semua port.
- OpenVPN pengguna Pasha masih semua port ke zona DC dan Client.
- Suricata mode IDS pcap, bukan IPS inline. Deteksi saja, tidak memblokir.
- Port forward WAN ke web server DMZ aktif, host DMZ belum terverifikasi hidup.

## Update mirror firmware, 17 Desember 2026 malam

Mirror default pkg.opnsense.org timeout dari r1. Empat belas mirror resmi dari daftar firmware OPNsense diuji dari r1 dengan file packagesite yang sama. Tercepat ServerBase Zurich, mirror-opnsense.serverbase.ch, 308.603 byte dalam 2,07 detik. Mirror diganti ke ServerBase, backup config tersimpan di r1 sebelum perubahan, repo pkg terverifikasi menunjuk mirror baru, katalog 922 paket terunduh bersih.

Update 26.7.11p2 dijalankan lewat launcher firmware resmi, 105 paket upgrade, 192 MiB unduhan. Fetch pertama gagal di paket icu, timeout pkg dinaikkan ke 120 detik dan retry ke 5, update diulang dan icu lolos. Di tengah fetch kedua, r1 offline dari Tailscale mulai 21.58 WIB dan belum kembali sampai 22.14 WIB, padahal peer lain di tailnet yang sama tetap terjangkau. Jadi update belum selesai dan pkg audit belum bisa diverifikasi bersih. Paket yang sudah terunduh tersimpan di cache r1, update tinggal dilanjutkan sesudah r1 hidup lagi, lalu verifikasi versi, pkg audit, dan layanan.
