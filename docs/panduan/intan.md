# Panduan Intan

## Peran
Pegang DMZ: web server dan client Ubuntu c1.

## VM dan zona
Web server di Z01-DMZ. Client Ubuntu c1 di Z02-Client.

## Langkah kerja
1. Nyalakan web server, cek Nginx jalan dan halaman terbuka.
2. Pastikan IP sesuai zona DMZ, gateway .1.
3. Daftarkan ulang client Ubuntu ke domain bila perlu.
4. Cek agent Wazuh web server Active dan log Nginx masuk.
5. Siapkan bukti serangan web untuk use case, misalnya SQL injection di lab saja.

## Verifikasi
Halaman web terbuka dari zona client, log muncul di Wazuh, screenshot hasil.

## Status jujur
Host DMZ belum diaudit tuntas. Anggap belum terbukti sampai uji di atas ada buktinya.
