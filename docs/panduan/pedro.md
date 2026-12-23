# Panduan Pedro

## Peran
Pegang database utama, database cadangan, dan Bastion. Honeypot Debian netinst rencana di Z01-DMZ.

## VM dan zona
DB primary Z06-DB-Primary 192.168.60.10. DB backup Z07-DB-Backup 192.168.70.10. Bastion Z01-DMZ 192.168.10.11. Honeypot rencana 192.168.10.12.

## Langkah kerja
1. Bangun ulang DB dan Bastion karena laptop lama rusak.
2. Atur IP dan gateway sesuai zona.
3. Uji koneksi aplikasi web ke DB primary lewat aturan OPNsense.
4. Uji backup dari primary ke backup, catat jadwal dan hasil.
5. Pasang honeypot terpisah, log kirim ke Wazuh, jangan beri akses ke zona dalam.

## Verifikasi
Query sederhana dari aplikasi berhasil, file backup ada dan bisa dibaca, login Bastion tercatat.

## Status jujur
Pembangunan ulang berjalan, belum terbukti selesai. Honeypot belum terpasang.
