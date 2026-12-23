# Internetworking (RKS302)

## Materi inti

Alamat IP dan subnet, routing antar jaringan, gateway, DNS, DHCP, dan layanan jaringan dasar. Di lab ini juga dipakai VPN untuk menghubungkan host yang beda lokasi.

## Diterapkan di PBL

- Jaringan lab dibagi tujuh zona subnet: DMZ, Client, SOC, Analyst, DC, DB Primary, DB Backup. Tiap zona punya subnet dan gateway sendiri di OPNsense.
- OPNsense jadi satu-satunya jalur routing antar zona. Ping antar zona hanya jalan saat OPNsense hidup, dan itu memang desainnya.
- Tailscale menghubungkan laptop anggota tim. Alamat Tailscale bisa diping langsung lewat VPN, alamat zona tetap lewat OPNsense.
- DNS domain lab berjalan di Domain Controller.
- Istilah VLAN diganti zona subnet, karena di lab tidak ada switch dan trunk. Namanya Z01-DMZ sampai Z07-DB-Backup.

## Belum diterapkan

- Jalur client ke DC lewat zona belum terbukti penuh. Login console DC dan client masih bermasalah pada audit terakhir.
- Aturan firewall antar zona belum didokumentasikan lengkap sebagai file.
- ACL Tailscale belum rapi.

## Langkah berikut

Buktikan jalur client ke DC: ping, DNS, LDAP, Kerberos, lalu login domain di console. Tulis aturan firewall antar zona di repo.
