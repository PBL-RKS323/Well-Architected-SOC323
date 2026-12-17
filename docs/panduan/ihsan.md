# Panduan Ihsan

## Peran
Pegang OPNsense dan host analis. Laptopmu menjalankan UbuntuServer s2.

## VM dan zona
OPNsense r1 gateway .1 semua zona. s2 di Z04-Analyst 192.168.40.10, isi MISP dan TheHive.

## Langkah kerja
1. Nyalakan OPNsense sebelum tim uji antar zona.
2. Cek interface tiap zona aktif dan aturan firewall tidak berubah diam-diam.
3. Cek MISP dan TheHive terbuka dari host.
4. Catat perubahan aturan: tanggal, zona asal, zona tujuan, alasan.

## Verifikasi
Ping gateway tiap zona, MISP dan TheHive login page terbuka, screenshot dashboard.

## Istilah
MISP menyimpan indikator ancaman. TheHive mencatat insiden. Keduanya alat analis, bukan pendeteksi utama.

## Status
OPNsense sehat dan s2 terverifikasi 15 Desember 2026. Tetap cek ulang tiap sesi.
