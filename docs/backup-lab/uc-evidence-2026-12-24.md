# Bukti UC backup lab, 24 Desember 2026

Dokumen ini hanya backup lab. Lab utama terpisah dan tidak dibuktikan
oleh hasil di sini. Semua waktu WIB.

## Definisi yang dipakai

RPP revisi 20 Desember 2026, bagian 3.3, memprioritaskan empat use case:

- UC-01 SQL Injection. Target web Nginx Z01-DMZ, log `access.log`,
  uji dari attacker eksternal, severity High.
- UC-02 Brute Force. Target SSH Linux dan RDP Windows, log `auth.log`
  dan Event ID 4625, uji Hydra, severity High.
- UC-03 Indikator Malware. Target endpoint, log FIM Wazuh dan Sysmon,
  uji berkas EICAR, severity Critical.
- UC-04 Port Scanning. Target pengintaian jaringan, log Suricata dan
  firewall, uji Nmap ke Z01-DMZ, severity Medium.

Catatan beda sumber: `docs/tracker/tracker.md` dan
`docs/mata-kuliah/soc-essential.md` memakai penomoran lama
UC-01 brute force, UC-02 SQL injection, UC-03 port scanning,
UC-04 privilege escalation. Penomoran RPP revisi yang dipakai di sini.

## Kondisi uji

Backup lab 11 dari 11 VM ber-Tailscale hidup pada pagi 24 Desember 2026.
Lab utama r1, s1, s2, dan DC tidak menjawab, jadi uji jalan di backup
lab. Attacker-backup di luar Tailscale dan tidak bisa dipicu dari sini,
jadi pemicu memakai VM backup lain di lab sendiri. Jalur Cloudflare,
sqlmap, Hydra, dan Nmap dari attacker eksternal belum dibuktikan.

Verifikasi alert Wazuh, eksekusi Shuffle, dan alert TheHive terhalang
pemeriksaan tambahan Tailscale SSH ke s1-backup dan s2-backup. Status
di bawah membedakan pemicu dan log lokal yang terbukti dari alert
terpusat yang belum terverifikasi.

## UC-01 SQL Injection

- Tujuan: payload SQL injection tercatat di log akses Nginx web-backup.
- Langkah: 09:16:23 sampai 09:16:27, linux-client-backup mengirim
  empat permintaan GET berisi pola `OR '1'='1`, `UNION SELECT`,
  `admin'--`, dan `OR 1=1--` ke web-backup.
- Hasil: empat baris `access.log` tercatat, sumber 100.125.84.56,
  status 404. Contoh: `GET /produk?id=1 UNION SELECT username,password
  FROM users` pada 09:16:24.
- Status: pemicu dan log lokal terbukti. Alert Wazuh belum terverifikasi.
  Belum lolos penuh.

## UC-02 Brute Force

- Tujuan: percobaan login SSH berulang tercatat di `auth.log`.
- Langkah: 09:16:51 sampai 09:17:00 dan 09:17:40 sampai 09:17:51,
  db-primary-backup mencoba SSH sebagai user tidak valid
  `soc-uc02-test` ke web-backup, total 18 percobaan.
- Hasil: `auth.log` mencatat `Invalid user soc-uc02-test from
  100.66.139.100` berulang mulai 09:16:56.
- Rantai alert: screenshot Telegram grup SOC 323 dari Yudha menunjukkan
  alert Wazuh level 10 rule 5712 `sshd: brute force trying to get access
  to the system. Non existent user.` agent web-backup pukul 09:17,
  dengan follow-up AbuseIPDB `100.66.139.100` IP privat/Tailscale
  dilewati. Srcip terisi, tidak kosong seperti rule 2502 kemarin.
- Status: pemicu, log lokal, alert Wazuh, dan notifikasi Telegram
  terbukti. Eksekusi Shuffle dan alert TheHive belum diverifikasi dari
  log karena SSH s1-backup terhalang pemeriksaan Tailscale.

## UC-03 Indikator Malware EICAR

- Tujuan: berkas uji EICAR terdeteksi di endpoint Windows.
- Langkah: 09:18:08, berkas uji EICAR standar ditulis ke
  `C:\Users\Public\eicar-test.com` di wc-backup.
- Hasil: Microsoft Defender mendeteksi `Virus:DOS/EICAR_Test_File`
  pukul 09:18:09, Event ID 1116, severity Severe. Berkas sudah tidak
  ada saat dicek ulang 09:25:47, terkarantina atau terhapus Defender.
- Status: deteksi endpoint terbukti. Alert Wazuh belum terverifikasi,
  FIM dan Sysmon tidak dibuktikan oleh uji ini. Belum lolos penuh.

## UC-04 Port Scanning

- Tujuan: pemindaian port tercatat Suricata atau firewall.
- Langkah: 09:20:17 sampai 09:21:18, linux-client-backup memindai
  port 1 sampai 200 ke 192.168.10.1 dan 192.168.10.11. Pukul 09:23:26
  sampai 09:23:46 pemindaian yang sama ke WAN r1-backup
  192.168.104.132. Tidak ada port terbuka yang terdeteksi pemindai.
- Hasil: `eve.json` Suricata di r1-backup tidak memuat catatan dari
  alamat pemindai, tetapi log filter OPNsense mencatat 202 baris block
  dari 192.168.104.136 ke 192.168.104.132, contoh port 200 pukul
  09:23:47 WIB di antarmuka em0.
- Rantai alert: screenshot Telegram grup SOC 323 dari Yudha menunjukkan
  alert Wazuh level 10 rule 87702 `Multiple pfSense firewall blocks`
  agent s1-backup pukul 09:23, follow-up AbuseIPDB `192.168.104.136`
  IP privat dilewati. Srcip terisi.
- Status: deteksi firewall, alert Wazuh, dan notifikasi Telegram
  terbukti. Deteksi Suricata untuk uji ini tidak terbukti, eksekusi
  Shuffle dan alert TheHive belum diverifikasi dari log.

## Checklist

- [x] Definisi UC dibaca dari RPP revisi, beda penomoran dicatat.
- [x] UC-01 pemicu dan log Nginx.
- [x] UC-02 pemicu dan log auth.
- [x] UC-03 deteksi EICAR di endpoint.
- [x] UC-04 deteksi firewall, alert Wazuh, notifikasi Telegram.
- [ ] Alert Wazuh per UC terverifikasi di s1-backup.
- [ ] Eksekusi Shuffle, alert TheHive, notifikasi Telegram per UC.
- [x] Srcip AbuseIPDB terisi pada alert UC-02 dan UC-04, IP privat dilewati.
- [ ] Perbaikan srcip AbuseIPDB khusus rule 2502 bila masih kosong.
- [ ] Uji dari attacker-backup dengan Nmap dan Hydra.

## Langkah berikutnya

1. Yudha menyetujui pemeriksaan Tailscale SSH, lalu alert Wazuh,
   Shuffle, dan TheHive untuk pemicu 09:16 sampai 09:23 diverifikasi.
2. Perbaiki srcip AbuseIPDB di s1-backup dan verifikasi dengan satu
   alert uji.
3. UC-04 diulang dari attacker-backup atau jalur yang benar-benar
   melewati antarmuka Suricata.
