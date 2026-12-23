# Tracker PBL SOC 323

Diperbarui 17 Desember 2026. Selesai berarti ada bukti cek, bukan klaim.

## Ringkasan

| Bagian | Selesai | Total | Persentase |
| --- | ---: | ---: | ---: |
| Semua zona | 16 | 40 | 40% |
| Backlog SIAP | 5 | 14 | 36% |
| Bukti UC | 0 | 4 | 0% |

Persentase zona dihitung dari ceklis di bawah. Ceklis per orang tidak dihitung ulang ke total.

## Milestone

- [ ] Milestone 4, 21 Desember 2026
- [ ] Milestone 5, 28 Desember 2026

Tanggal ini belum ada di SIAP.

## Per zona

### Z01-DMZ, 1 dari 5, 20%

- [x] Gateway 192.168.10.1 hidup
- [ ] Web server terverifikasi
- [ ] Honeypot Debian terpasang
- [ ] Log DMZ masuk Wazuh
- [ ] Bukti uji DMZ tersimpan

### Z02-Client, 3 dari 6, 50%

- [x] Gateway 192.168.20.1 hidup
- [x] VM client berjalan
- [x] Client pernah join domain
- [ ] Login console terbukti
- [ ] Jalur client ke DC terbukti
- [ ] Agent Wazuh aktif sekarang

### Z03-SOC, 3 dari 6, 50%

- [x] Gateway 192.168.30.1 hidup
- [x] Wazuh manager jalan
- [x] Shuffle jalan
- [ ] Agent semua host aktif
- [ ] Uji SOAR ujung ke ujung
- [ ] Bukti UC tersimpan

### Z04-Analyst, 4 dari 5, 80%

- [x] Gateway 192.168.40.1 hidup
- [x] MISP jalan
- [x] TheHive jalan
- [x] SSH key Connor terdaftar di s2
- [ ] Bukti integrasi MISP dan TheHive

### Z05-DC, 3 dari 6, 50%

- [x] Gateway 192.168.50.1 hidup
- [x] VM DC berjalan
- [x] AD DS dan DNS pernah jalan
- [ ] Login console terbukti
- [ ] Jalur client ke DC terbukti
- [ ] Agent Wazuh aktif sekarang

### Z06-DB-Primary, 1 dari 6, 17%

- [x] Gateway 192.168.60.1 hidup
- [ ] VM selesai dibangun ulang
- [ ] Layanan database jalan
- [ ] Replikasi ke backup jalan
- [ ] Agent Wazuh aktif
- [ ] Bukti uji tersimpan

### Z07-DB-Backup, 1 dari 6, 17%

- [x] Gateway 192.168.70.1 hidup
- [ ] VM selesai dibangun ulang
- [ ] Layanan database jalan
- [ ] Replikasi dari primary jalan
- [ ] Agent Wazuh aktif
- [ ] Bukti uji tersimpan

## Per orang

### Yudha, 3 dari 6, 50%

- [x] Wazuh di s1
- [x] Shuffle di s1
- [x] Dokumentasi repo
- [ ] SIAP diperbarui
- [ ] Bukti UC-01 sampai UC-04
- [ ] Laporan akhir, poster, video

### Ihsan, 4 dari 6, 67%

- [x] OPNsense r1 jalan
- [x] MISP di s2
- [x] TheHive di s2
- [x] SSH key Connor di r1 dan s2
- [ ] Bukti aturan firewall per zona
- [ ] Nama VNE diganti Z01 sampai Z07

### Pasha, 2 dari 6, 33%

- [x] VM DC berjalan
- [x] VM client berjalan
- [ ] Login console DC dan client
- [ ] Jalur client ke DC
- [ ] Agent Wazuh DC dan client aktif
- [ ] Uji serangan untuk UC

### Intan, 0 dari 5, 0%

Belum ada item yang terverifikasi ulang.

- [ ] Web server DMZ
- [ ] Linux client
- [ ] Agent Wazuh DMZ
- [ ] Bukti uji SQL injection
- [ ] Catatan konfigurasi

### Pedro, 0 dari 6, 0%

Belum ada item yang terverifikasi ulang.

- [ ] DB primary
- [ ] DB backup
- [ ] Bastion
- [ ] Honeypot Debian
- [ ] Replikasi database
- [ ] Bukti uji tersimpan

## SIAP

- Backlog: 5 Done dari 14, 36%.
- Logbook terakhir 31 Oktober 2026. Belum ada entri November dan Desember.
- Agenda dan visitasi kosong.
- Folder Drive dokumen pendukung kosong.
- Klaim AD 100% di presentasi ATS belum cocok dengan login DC terakhir.

## Use case

- [ ] UC-01 brute force, bukti belum ada
- [ ] UC-02 SQL injection, bukti belum ada
- [ ] UC-03 port scanning, bukti belum ada
- [ ] UC-04 privilege escalation, bukti belum ada

## Berikutnya

1. Bereskan login DC dan client.
2. Buktikan jalur client ke DC dan agent Wazuh.
3. Selesaikan host Intan dan Pedro.
4. Pasang honeypot di Z01-DMZ.
5. Jalankan UC-01 sampai UC-04, simpan bukti.
6. Perbarui SIAP.
