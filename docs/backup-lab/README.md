# Backup Lab SOC 323

Status per 23 Desember 2026. Dokumen ini khusus backup lab dan terpisah dari lab utama. Status di sini tidak mengubah status lab utama.

English version: [README.en.md](README.en.md)

## Ringkasan

Backup lab selesai dibangun dengan 12 VM di dua PC lab, mon6 dan mon3. Semua VM mempunyai snapshot awal. Wazuh, MISP, dan TheHive sudah terpasang. Sepuluh agen Wazuh berstatus Active.

## VM di mon6

| VM | Peran | Status |
|---|---|---|
| r1-backup | OPNsense, gateway zona | Online, snapshot awal ada |
| s1-backup | Wazuh manager, indexer, dashboard | Online, snapshot sesudah Wazuh ada |
| s2-backup | MISP dan TheHive dengan Docker | Online, snapshot sesudah MISP dan TheHive ada |
| bastion-backup | Bastion | Online, snapshot awal ada |
| honeypot-backup | Honeypot | Online, snapshot awal ada |
| linux-client-backup | Linux client | Online, snapshot awal ada |

## VM di mon3

| VM | Hostname | Peran | Status |
|---|---|---|---|
| dc-backup | WS1-DC-BACK | Windows Server, calon domain controller | Online, snapshot awal ada |
| wc-backup | SOC-CLIENT-BACK | Windows 11 Pro client | Online, snapshot awal ada |
| db-primary-backup | db-primary-backup | Database primary | Online, snapshot awal ada |
| db-backup-backup | db-backup-backup | Database backup | Online, snapshot awal ada |
| web-backup | web-backup | Web server | Online, snapshot awal ada |
| attacker-backup | attacker-backup | Kali Linux, user hacker, di luar Tailscale | Desktop terbukti, snapshot awal ada |

## Wazuh

- Wazuh 4.14.12 all-in-one di s1-backup.
- Dashboard: https://100.110.21.41
- Sepuluh agen Active dengan ID 000 sampai 009.
- Nama agen sama dengan nama VM: s1-backup, dc-backup, s2-backup, bastion-backup, wc-backup, honeypot-backup, db-primary-backup, linux-client-backup, db-backup-backup, dan web-backup.
- Dashboard menampilkan sembilan agen karena agen lokal manager s1-backup dengan ID 000 tidak ditampilkan di daftar Agents.

## MISP dan TheHive

- Docker di s2-backup.
- MISP v3.0.1: https://100.75.214.29:8443
- TheHive 5.2.16: http://100.75.214.29:9000
- Versi image dikunci, tidak memakai latest yang berubah sendiri.
- Port GUI hanya terikat ke IP Tailscale dan IP zona.
- Password admin disimpan di luar repository dan tidak dicatat di dokumen ini.

## Catatan kejadian

- db-primary-backup sempat hang dengan pesan kernel task blocked. VM di-reboot dan pulih. SSH, IP zona, dan Tailscale terbukti kembali.

## Belum selesai

- Syslog r1-backup ke Wazuh belum dibuat.
- Integrasi MISP dan TheHive belum diuji dengan Test dan Add.
- TheHive masih HTTP, HTTPS belum dibuat.
- dc-backup belum dipromosikan menjadi domain controller.
- wc-backup belum join domain.
- PostgreSQL dan replikasi di database backup belum dibuat.
- Bukti UC-01 sampai UC-04 belum dibuat.
