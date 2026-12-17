# Zona Subnet SOC 323

Segmentasi jaringan lab Well Architected SOC 323 adalah zona subnet, bukan VLAN. Tidak ada switch fisik atau virtual dengan trunk 802.1Q dan tidak ada tag VLAN. Setiap zona adalah subnet terpisah pada interface OPNsense, dan OPNsense menjadi router serta firewall antar-zona. Tanpa OPNsense, trafik antar-zona subnet tidak berjalan. Akses lewat alamat Tailscale adalah jalur VPN terpisah dan tidak menggantikan routing antar-zona.

Penamaan mengikuti fungsi dan tingkat kepercayaan zona, sejalan dengan prinsip segmentasi pada Purdue Model dan Zero Trust NIST SP 800-207: kode urut, fungsi, lalu subnet pada dokumentasi.

## Nama resmi

| Zona | Fungsi | Subnet desain lab terakhir | Gateway |
|---|---|---|---|
| Z01-DMZ | Web server dan honeypot yang diekspos sebagai target uji | 192.168.10.0/27 | 192.168.10.1 |
| Z02-Client | Windows client dan Ubuntu client | 192.168.20.0/25 | 192.168.20.1 |
| Z03-SOC | Wazuh, Shuffle, dan layanan SOC | 192.168.30.0/26 | 192.168.30.1 |
| Z04-Analyst | MISP dan TheHive | 192.168.40.0/28 | 192.168.40.1 |
| Z05-DC | Domain controller dan DNS | 192.168.50.0/27 | 192.168.50.1 |
| Z06-DB-Primary | Database primary | 192.168.60.0/28 | 192.168.60.1 |
| Z07-DB-Backup | Database backup | 192.168.70.0/28 | 192.168.70.1 |

## Pemakaian nama

- Virtual Network Editor: beri nama VMnet `Z01-DMZ`, `Z02-Client`, `Z03-SOC`, `Z04-Analyst`, `Z05-DC`, `Z06-DB-Primary`, `Z07-DB-Backup`. Mengganti label VMnet tidak mengubah subnet atau gateway, asal VM tetap terhubung ke VMnet yang sama.
- OPNsense: deskripsi interface memakai nama zona yang sama.
- Dokumentasi dan laporan: tulis "zona subnet", bukan "VLAN", untuk segmentasi lab ini.
- KeePass: satu entri per zona berisi nama zona, subnet, gateway, interface OPNsense, VM penghuni, dan host fisik. Password dan token hanya di KeePass, tidak di repository.

## Pemetaan label lama

Dokumen konteks lama memakai nomor 10, 20, 77, 80, 84, 85, dan 99. Pemetaannya: 10 menjadi Z01-DMZ, 20 menjadi Z02-Client, 99 menjadi Z03-SOC, 77 menjadi Z04-Analyst, 80 menjadi Z05-DC, 84 menjadi Z06-DB-Primary, 85 menjadi Z07-DB-Backup.

## Rekonsiliasi yang masih terbuka

Subnet pada dokumen konteks lama untuk Z03-SOC, Z04-Analyst, Z05-DC, Z06-DB-Primary, dan Z07-DB-Backup masih memakai nomor lama 99, 77, 80, 84, dan 85, sedangkan desain lab terakhir memakai 30, 40, 50, 60, dan 70 seperti tabel di atas. Penamaan ulang ini tidak mengubah subnet atau gateway di mana pun. Tim perlu memutuskan satu sumber kebenaran alamat, lalu memperbarui dokumen konteks, aturan OPNsense, dan bukti uji dalam satu perubahan terpisah yang terverifikasi di lab.

Istilah VLAN pada transkripsi RPP, materi mata kuliah switching, dan nama menu OPNsense dipertahankan. Itu konteks historis dan nama fitur, bukan nama zona lab.
