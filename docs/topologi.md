# Topologi Lab SOC 323

[English](topology.md)

Jaringan lab dibagi tujuh zona subnet. Routing dan firewall antar zona lewat OPNsense. Ini segmentasi subnet virtual, bukan VLAN fisik.

| Zona | Subnet | Isi |
|---|---|---|
| Z01-DMZ | 192.168.10.0/27 | Web server, Bastion, honeypot (rencana) |
| Z02-Client | 192.168.20.0/25 | Windows client, Ubuntu client |
| Z03-SOC | 192.168.30.0/26 | Wazuh, Shuffle |
| Z04-Analyst | 192.168.40.0/28 | MISP, TheHive |
| Z05-DC | 192.168.50.0/27 | Domain controller |
| Z06-DB-Primary | 192.168.60.0/28 | Database utama |
| Z07-DB-Backup | 192.168.70.0/28 | Database cadangan |

Gateway tiap zona adalah alamat .1 di OPNsense.

## Honeypot

Honeypot direncanakan di Z01-DMZ, alamat 192.168.10.12, memakai Debian netinst. Statusnya belum terpasang, jadi belum bisa disebut berjalan.

Perannya mendeteksi pemindaian dan percobaan masuk di DMZ. Lognya nanti dikirim ke Wazuh di Z03-SOC.

Aturan firewall yang direncanakan:

- Honeypot tidak boleh membuka koneksi ke zona internal.
- Hanya log ke Wazuh yang diizinkan keluar dari honeypot.
- Akses admin ke honeypot hanya lewat Bastion.

## Diagram

```mermaid
flowchart TB
    NET[Internet / penyerang] --> OPN[OPNsense]
    OPN --> Z01[Z01-DMZ<br/>web, Bastion<br/>honeypot 192.168.10.12 rencana]
    OPN --> Z02[Z02-Client]
    OPN --> Z03[Z03-SOC<br/>Wazuh, Shuffle]
    OPN --> Z04[Z04-Analyst<br/>MISP, TheHive]
    OPN --> Z05[Z05-DC]
    OPN --> Z06[Z06-DB-Primary]
    OPN --> Z07[Z07-DB-Backup]
    Z01 -. log honeypot .-> Z03
```
