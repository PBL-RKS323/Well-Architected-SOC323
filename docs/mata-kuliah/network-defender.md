# Network Defender Essential (RKS303)

## Materi inti

Pertahanan jaringan: firewall, segmentasi, kontrol akses, hardening host, dan pemantauan lalu lintas.

## Diterapkan di PBL

- Segmentasi tujuh zona subnet memisahkan DMZ, client, SOC, analyst, DC, dan database. Database tidak satu zona dengan client.
- OPNsense memegang aturan lalu lintas antar zona.
- Bastion direncanakan sebagai pintu masuk administrasi ke zona database.
- Honeypot Debian direncanakan di zona DMZ untuk memancing dan mencatat serangan. Statusnya belum terpasang.
- Akses antar laptop tim lewat Tailscale, bukan membuka port ke internet.

## Belum diterapkan

- Honeypot belum terpasang dan belum mengirim log ke Wazuh.
- Bastion dan database primary dan backup sedang dibangun ulang setelah laptop Pedro rusak.
- Hardening tiap VM belum dicek satu per satu dan belum ada catatannya.
- Aturan firewall belum tersimpan sebagai file yang bisa diaudit.

## Langkah berikut

Pasang honeypot di DMZ, selesaikan Bastion dan database, lalu catat aturan firewall dan hasil cek hardening tiap host.
