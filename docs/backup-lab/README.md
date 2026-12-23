# Backup Lab SOC 323

Status per 23 Desember 2026. Dokumen ini khusus backup lab dan terpisah dari lab utama. Status di sini tidak mengubah status lab utama.

English version: [README.en.md](README.en.md)

## Ringkasan

Backup lab selesai dibangun dengan 12 VM di dua PC lab, mon6 dan mon3. Semua VM mempunyai snapshot awal. Wazuh, MISP, TheHive, Shuffle, notifikasi Telegram, AbuseIPDB, nginx, PostgreSQL, Cowrie, dan Active Directory sudah terpasang. Sepuluh agen Wazuh berstatus Active. Rantai alert Wazuh ke Shuffle, TheHive, dan Telegram terbukti, dan integrasi MISP ke TheHive terbukti.

## VM di mon6

| VM | Peran | Status |
|---|---|---|
| r1-backup | OPNsense, gateway zona | Online, syslog dan Suricata terbukti, snapshot tahap ada |
| s1-backup | Wazuh dan Shuffle | Online, snapshot sesudah Wazuh ada |
| s2-backup | MISP dan TheHive dengan Docker | Online, snapshot sesudah MISP dan TheHive ada |
| bastion-backup | Bastion | Online, snapshot awal ada |
| honeypot-backup | Honeypot Cowrie | Online, Cowrie dan isolasi terbukti, snapshot tahap ada |
| linux-client-backup | Linux client | Online, snapshot awal ada |

## VM di mon3

| VM | Hostname | Peran | Status |
|---|---|---|---|
| dc-backup | WS1-DC-BACK | Domain controller soc323.local | Online, AD dan GPO terbukti, snapshot tahap ada |
| wc-backup | SOC-CLIENT-BACK | Windows 11 Pro client domain | Online, domain join dan GPO client terbukti, snapshot tahap ada |
| db-primary-backup | db-primary-backup | PostgreSQL primary | Online, replikasi streaming terbukti, snapshot tahap ada |
| db-backup-backup | db-backup-backup | PostgreSQL standby | Online, replikasi dan pg_dump terbukti, snapshot tahap ada |
| web-backup | web-backup | Web server nginx | Online, HTTP 200 dan log Wazuh terbukti, snapshot tahap ada |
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
- Integrasi MISP ke TheHive terbukti. Test koneksi sukses, server `MISP-SOC323` tersimpan, interval sinkronisasi 5 menit, dan event uji MISP ID 1 terimpor menjadi alert TheHive.

## Shuffle dan otomasi alert

- Shuffle 2.3.0 di s1-backup dengan Docker, GUI https://100.110.21.41:3443
- Workflow `Wazuh Alert Receiver` menerima alert Wazuh level 10 ke atas. Eksekusi workflow terbukti FINISHED, bukan hanya webhook diterima.
- Alert TheHive tercipta dari Shuffle. Organisasi TheHive `SOC323`, user service `shuffle@soc323.local`. Alert contoh dari rule 5712 di web-backup, status New, belum dipromosi jadi case.
- Notifikasi Telegram lewat bot @soc323_bot ke grup terbukti. Pesan alert Wazuh masuk ke grup.
- AbuseIPDB terpasang sebagai action sesudah Telegram dan action-nya jalan. Catatan: pada alert rule 2502 pesan lanjutan menyebut srcip kosong atau tidak valid, jadi pengambilan field srcip perlu diperbaiki supaya skor IP publik benar-benar dicek.
- Semua password, token, dan API key disimpan di luar repository dan tidak dicatat di dokumen ini.

## Web, database, dan honeypot

- Nginx di web-backup sehat, HTTP 200 lokal dan dari s1-backup. Log nginx masuk Wazuh, uji 404 memicu rule 31101. Snapshot `web-backup-nginx-awal`.
- PostgreSQL 18.7 di db-primary-backup dan db-backup-backup. Replikasi streaming primary ke standby lewat Tailscale terbukti: baris uji di primary muncul di backup, insert di backup ditolak read-only, dan pg_dump harian terjadwal dengan satu dump terbukti berhasil. Replikasi belum lewat jalur zona karena VMnet antar PC tidak menyambung. Snapshot `db-primary-backup-postgres-awal` dan `db-backup-backup-postgres-awal`.
- Cowrie honeypot di honeypot-backup jalan di port 2222 SSH dan 2223 Telnet, SSH asli VM tetap port 22. Uji dari bastion-backup tercatat dan alert Wazuh rule 100101 muncul. Isolasi nftables terbukti: input default drop, hanya SSH manajemen lewat Tailscale dan port honeypot yang terbuka. Snapshot `honeypot-backup-cowrie-awal`.

## Active Directory dan GPO

- Domain backup lab `soc323.local`, berbeda dari `ws1.local` lab utama supaya forest tidak bentrok. dc-backup adalah domain controller pertama dengan DNS.
- OU `SOC323` berisi `Users`, `Workstations`, dan `Servers`. User `analyst1@soc323.local` enabled dan masuk grup `SOC Analysts`.
- Password policy domain: kompleksitas aktif, minimum 12 karakter, history 5, lockout 5 kali selama 15 menit.
- GPO `SOC323-Baseline` linked ke domain root: audit logon, logoff, account lockout, dan special logon, screen lock 600 detik dengan password, dan Security log 1 GB. GPO terbukti Applied di DC dan computer policy wc-backup berhasil update sesudah NRPT `.soc323.local` diarahkan ke DC.
- wc-backup berhasil domain join ke `soc323.local`. SSH client kembali sesudah aturan firewall OpenSSH ditambah profil Domain.
- Password domain, DSRM, dan analyst1 tersimpan hanya di DC pada folder `C:\ProgramData\SOC323`, nilainya tidak dicatat di dokumen ini.
- Snapshot `dc-backup-ad-awal` dan `wc-backup-domain-awal`.

## Checklist status

- [x] 12 VM terinstall dan snapshot awal diambil
- [x] Wazuh 4.14.12 dan 10 agen Active
- [x] MISP dan TheHive Docker
- [x] OPNsense syslog ke Wazuh dan Suricata IDS
- [x] Shuffle menerima alert Wazuh level 10 ke atas, eksekusi FINISHED
- [x] Alert TheHive tercipta dari Shuffle
- [x] Notifikasi Telegram grup terbukti
- [x] AbuseIPDB terpasang dan action jalan
- [x] Integrasi MISP dan TheHive Test/Add, event uji terimpor
- [ ] Perbaikan field srcip AbuseIPDB
- [x] Nginx web-backup HTTP 200, log masuk Wazuh
- [x] PostgreSQL dan replikasi streaming database backup
- [x] AD promotion dc-backup, domain join wc-backup, dan GPO
- [x] Layanan honeypot Cowrie dan isolasi
- [ ] TheHive HTTPS
- [ ] Akun analyst per anggota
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
| web-backup | `web-backup-nginx-awal` | Nginx HTTP 200 dan log Wazuh terbukti |
| db-primary-backup | `db-primary-backup-postgres-awal` | PostgreSQL primary dan replikasi terbukti |
| db-backup-backup | `db-backup-backup-postgres-awal` | PostgreSQL standby dan pg_dump terbukti |
| honeypot-backup | `honeypot-backup-cowrie-awal` | Cowrie dan isolasi terbukti |
| dc-backup | `dc-backup-ad-awal` | AD domain soc323.local dan GPO terbukti |
| wc-backup | `wc-backup-domain-awal` | Domain join, GPO client, dan SSH terbukti |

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

- Bukti UC-01 sampai UC-04 belum dibuat.
- Field srcip AbuseIPDB perlu diperbaiki, contoh kosong pada rule 2502.
- TheHive masih HTTP, HTTPS belum dibuat.
- Akun analyst per anggota belum dibuat.
- Update firmware OPNsense belum dikerjakan.
- IaC backup lab belum dibuat.
- SIAP, logbook, dan backlog belum diperbarui.
