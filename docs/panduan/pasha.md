# Panduan Pasha

## Peran
Pegang Windows Server Domain Controller, client Windows, dan VM attacker.

## VM dan zona
WS1-DC di Z05-DC 192.168.50.10. SOC-CLIENT-01 di Z02-Client 192.168.20.10.

## Langkah kerja
1. Nyalakan DC dulu, tunggu sampai login screen siap.
2. Login console DC dengan akun admin domain. Keyboard pastikan English US.
3. Nyalakan client, login domain dengan user demo.
4. Ping client ke DC, cek DNS, LDAP, Kerberos.
5. Cek agent Wazuh DC dan client Active.

## Verifikasi
Foto atau screenshot login console berhasil, hasil ping, status agent. Tanpa login console, belum selesai.

## Status jujur
VM jalan dan IP sesuai desain, tapi login ditolak pada audit 17 Desember 2026. Penyebab belum pasti, kemungkinan password atau status akun. Jangan coba berulang sampai lockout. Konfirmasi password yang benar di console DC dulu.
