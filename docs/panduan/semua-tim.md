# Panduan Semua Tim

## Proyek ini apa

Well Architected SOC 323 adalah lab keamanan jaringan. Ada aplikasi web target, server database, domain controller, client Windows, dan pusat pantau keamanan. Pusat pantau menerima log, mendeteksi serangan, lalu mengirim alert.

SOC artinya Security Operations Center, tim atau pusat yang memantau keamanan. Lab ini meniru kerja SOC dalam skala kecil.

## Zona jaringan

Jaringan dibagi tujuh zona subnet. Ini bukan VLAN fisik, karena tidak ada switch dan trunk. Tiap zona subnet sendiri, OPNsense yang mengatur lalu lintas antar zona.

| Zona | Subnet | Isi |
|---|---|---|
| Z01-DMZ | 192.168.10.0/27 | Web server, Bastion, honeypot rencana |
| Z02-Client | 192.168.20.0/25 | Client Windows dan Ubuntu |
| Z03-SOC | 192.168.30.0/26 | Wazuh dan Shuffle di s1 |
| Z04-Analyst | 192.168.40.0/28 | MISP dan TheHive di s2 |
| Z05-DC | 192.168.50.0/27 | Domain Controller |
| Z06-DB-Primary | 192.168.60.0/28 | Database utama |
| Z07-DB-Backup | 192.168.70.0/28 | Database cadangan |

Gateway tiap zona alamat .1 di OPNsense. Kalau OPNsense mati, antar zona tidak bisa ping alamat subnet. Alamat Tailscale tetap bisa, karena itu jalur VPN langsung antar mesin.

DMZ artinya zona yang boleh diakses dari luar, tapi terpisah dari jaringan dalam. Honeypot adalah mesin umpan untuk menarik dan mencatat serangan, rencananya Debian netinst di Z01-DMZ, belum terpasang.

## Istilah yang sering dipakai

- Wazuh: pengumpul log dan pendeteksi serangan.
- Shuffle: otomasi alert, meneruskan peringatan ke Telegram.
- MISP: tempat menyimpan indikator ancaman, misalnya alamat IP penyerang.
- TheHive: tempat mencatat dan menangani insiden.
- Domain Controller: server pusat akun Windows, mengatur login dan aturan client.
- Bastion: pintu masuk admin yang diawasi, lompatan sebelum masuk server dalam.
- Agent Wazuh: program kecil di tiap VM yang mengirim log ke Wazuh pusat.

## Cara kerja tim

1. Kerjakan VM yang jadi tanggung jawabmu.
2. Setiap selesai satu langkah, uji dan catat buktinya: perintah, hasil, tanggal.
3. Simpan bukti di repo, folder evidence.
4. Update logbook SIAP sesuai bukti, jangan lebih.
5. Password hanya di password manager, jangan di chat dan jangan di repo.

## Verifikasi dasar

- Ping gateway zona sendiri.
- Ping VM tujuan antar zona, catat berhasil atau gagal.
- Cek agent Wazuh status Active di dashboard.
- Cek log masuk setelah aksi uji, misalnya login gagal.
- Screenshot hasil, simpan dengan nama jelas dan tanggal.

## Status jujur saat ini

Terbukti: OPNsense sehat, MISP dan TheHive di Z04, Wazuh di s1 jalan.
Belum terbukti: login console DC dan client, jalur client ke DC, agent DC dan client aktif lagi, host Intan dan Pedro selesai, bukti use case UC-01 sampai UC-04.
