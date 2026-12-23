# Backup Lab SOC 323

Status per 23 Desember 2026. Dokumen ini khusus backup lab dan terpisah dari lab utama. Status di sini tidak mengubah status lab utama.

English version: [README.en.md](README.en.md)

## Ringkasan

Backup lab selesai dibangun dengan 12 VM di dua PC lab, mon6 dan mon3. Semua VM mempunyai snapshot awal. Wazuh, MISP, TheHive, Shuffle, notifikasi Telegram, dan AbuseIPDB sudah terpasang. Sepuluh agen Wazuh berstatus Active. Rantai alert Wazuh ke Shuffle, TheHive, dan Telegram sudah terbukti.

## VM di mon6

| VM | Peran | Status |
|---|---|---|
| r1-backup | OPNsense, gateway zona | Online, syslog dan Suricata terbukti, snapshot tahap ada |
| s1-backup | Wazuh dan Shuffle | Online, snapshot sesudah Wazuh ada |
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

## OPNsense r1-backup

- Aturan Floating Pass dari jaringan Tailscale `100.64.0.0/10` ke This Firewall untuk port 443 dan 22. GUI dan SSH lewat Tailscale tetap bisa sesudah firewall dinyalakan lagi.
- Syslog ke Wazuh s1-backup terbukti. Event rule 5715 dari r1-backup masuk ke Wazuh.
- Suricata 8.0.6 jalan mode IDS di interface WAN dan LAN, 38.261 rule ET Open aktif. Mode IPS dan drop belum dipakai.
- Snapshot tahap: `r1-backup-syslog-suricata`.
- Catatan: template engine OPNsense rusak karena mismatch python dan expat di firmware ini, jadi update rules lewat GUI kemungkinan gagal. Rules kemarin diunduh manual dan terbukti jalan. Update firmware belum dikerjakan.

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

## Shuffle dan otomasi alert

- Shuffle 2.3.0 di s1-backup dengan Docker, GUI https://100.110.21.41:3443
- Workflow `Wazuh Alert Receiver` menerima alert Wazuh level 10 ke atas. Eksekusi workflow terbukti FINISHED, bukan hanya webhook diterima.
- Alert TheHive tercipta dari Shuffle. Organisasi TheHive `SOC323`, user service `shuffle@soc323.local`. Alert contoh dari rule 5712 di web-backup, status New, belum dipromosi jadi case.
- Notifikasi Telegram lewat bot @soc323_bot ke grup terbukti. Pesan alert Wazuh masuk ke grup.
- AbuseIPDB terpasang sebagai action sesudah Telegram dan action-nya jalan. Catatan: pada alert rule 2502 pesan lanjutan menyebut srcip kosong atau tidak valid, jadi pengambilan field srcip perlu diperbaiki supaya skor IP publik benar-benar dicek.
- Semua password, token, dan API key disimpan di luar repository dan tidak dicatat di dokumen ini.

## Checklist status

- [x] 12 VM terinstall dan snapshot awal diambil
- [x] Wazuh 4.14.12 dan 10 agen Active
- [x] MISP dan TheHive Docker
- [x] OPNsense syslog ke Wazuh dan Suricata IDS
- [x] Shuffle menerima alert Wazuh level 10 ke atas, eksekusi FINISHED
- [x] Alert TheHive tercipta dari Shuffle
- [x] Notifikasi Telegram grup terbukti
- [x] AbuseIPDB terpasang dan action jalan
- [ ] Integrasi MISP dan TheHive Test/Add
- [ ] Perbaikan field srcip AbuseIPDB
- [ ] Nginx web-backup
- [ ] PostgreSQL dan replikasi database backup
- [ ] AD promotion dc-backup, domain join wc-backup, dan GPO
- [ ] Layanan honeypot
- [ ] TheHive HTTPS
- [ ] Bukti UC-01 sampai UC-04
- [ ] IaC backup lab
- [ ] SIAP, logbook, dan backlog diperbarui

## Catatan kejadian

- db-primary-backup sempat hang dengan pesan kernel task blocked. VM di-reboot dan pulih. SSH, IP zona, dan Tailscale terbukti kembali.

## Snapshot per tahap

Snapshot dipakai seperti version control untuk VM. Ambil snapshot sesudah satu tahap terbukti jalan, sebelum perubahan besar berikutnya. Kalau konfigurasi berikutnya rusak, kembali ke snapshot tahap terakhir yang terbukti.

Aturan nama: `vm-tahap`, contoh `r1-backup-syslog-suricata`, `s1-backup-wazuh-awal`, dan `s2-backup-misp-thehive-awal`.

| VM | Snapshot | Tahap yang terbukti |
|---|---|---|
| Semua 12 VM | `*-awal` | OS terinstall, jaringan awal, snapshot awal |
| bastion-backup | `bastion-backup-awal` | Bastion awal |
| linux-client-backup | `linux-client-backup-awal` | Linux client awal |
| s1-backup | `s1-backup-wazuh-awal` | Wazuh terinstall |
| s2-backup | `s2-backup-misp-thehive-awal` | MISP dan TheHive terinstall |
| r1-backup | `r1-backup-zona-beres` | IP zona OPNsense selesai |
| r1-backup | `r1-backup-syslog-suricata` | Syslog ke Wazuh dan Suricata IDS terbukti |

Ambil snapshot di VMware:

1. Pilih VM, pastikan tahapnya sudah terbukti.
2. Menu VM, Snapshot, Take Snapshot.
3. Isi nama pola `vm-tahap`, lalu Take Snapshot.
4. Catat nama snapshot di dokumen ini.

Kembali ke snapshot:

1. Matikan atau pause VM kalau VMware memintanya.
2. Menu VM, Snapshot, Snapshot Manager.
3. Pilih snapshot tahap terakhir yang terbukti, lalu Go To atau Revert.
4. Nyalakan VM dan verifikasi layanannya lagi.

Snapshot memakai disk host. Contohnya disk mon6 turun dari 84,4 GB ke 78,4 GB sesudah snapshot `r1-backup-syslog-suricata`. Snapshot lama dirapikan sesudah Milestone 5. Jangan hapus snapshot tahap terakhir yang terbukti.

## Belum selesai

- Integrasi MISP dan TheHive belum diuji dengan Test dan Add.
- Field srcip AbuseIPDB perlu diperbaiki, contoh kosong pada rule 2502.
- Nginx di web-backup belum dibuat.
- PostgreSQL dan replikasi di database backup belum dibuat.
- dc-backup belum dipromosikan menjadi domain controller, wc-backup belum join domain, GPO belum dibuat.
- Layanan honeypot belum dibuat.
- TheHive masih HTTP, HTTPS belum dibuat.
- Update firmware OPNsense belum dikerjakan.
- Bukti UC-01 sampai UC-04 belum dibuat.
- IaC backup lab belum dibuat.
- SIAP, logbook, dan backlog belum diperbarui.
