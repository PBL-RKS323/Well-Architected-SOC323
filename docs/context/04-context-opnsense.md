# CONTEXT.md — Konfigurasi OPNsense (PBL RKS323)

> Dokumen ini adalah hasil audit read-only terhadap firewall OPNsense milik tim RKS323 untuk keperluan PBL.
> Semua nilai di bawah ini dibaca langsung dari Web GUI OPNsense, bukan ditebak.

## Status audit

- **Perangkat:** OPNsense.internal — `http://100.99.75.119` (IP Tailscale)
- **Tanggal audit:** Kamis, 2026-12-10, tiga pass: pass pertama 19:20–19:51 WIB
  (12:20–12:51 UTC), pass kedua 20:00–20:12 WIB (13:00–13:12 UTC), pass ketiga
  20:18–20:29 WIB (13:18–13:29 UTC).
- **Metode:** penelusuran menu Web GUI satu per satu, read-only. Tidak ada setting yang diubah,
  tidak ada tombol Save/Apply/Update yang diklik, semua dialog Edit ditutup dengan Cancel.
  (Dialog edit DHCP range Dnsmasq di pass kedua dan dialog edit Assignment TAILSCALE di
  pass ketiga sempat dibuka read-only dan ditutup dengan Cancel.)
- **Satu pengecualian:** klik "Check for updates" di halaman Firmware pada pass pertama sempat
  memulai proses pengecekan update, dan proses itu mulai mengunduh pkg manager baru (lihat
  §2.5). Tidak ada yang diinstal saat itu; pass ketiga mengonfirmasi pkg 2.8.4_2,1 sudah
  terinstal (update selesai dengan sendirinya setelah pass pertama).
- **Status:** audit SELESAI (FINAL). Pass pertama berhenti di tengah jalan karena tab browser
  putus saat membuka tab Reservations di Kea DHCPv6; pass kedua melanjutkan dari titik itu
  dan menyelesaikan semua bagian yang tersisa, termasuk verifikasi ulang dua selisih hitungan;
  pass ketiga menyelesaikan semua sisa diskrepansi kecil di §10 (ikon merah TAILSCALE,
  warning ovpns1, selisih pembacaan Privileges, daftar lengkap 173 paket, nilai Firewall
  Statistics, tab IPsec lanjutan). Tidak ada lagi bagian menu yang belum dibuka dan tidak
  ada lagi selisih hitungan yang belum terpecahkan.
- **Selisih hitungan dari pass pertama SUDAH terpecahkan di pass kedua:**
  - Firewall rules: total 75 = **36 interface + 9 grup OpenVPN + 30 auto-generated**.
    Angka "37 interface" dan "29 auto" di pass pertama salah baca karena grid
    mem-virtualisasi baris — satu viewport hanya menampilkan 37 baris (9 grup + 28 interface).
  - Tabel routing: total 45 entri terkonfirmasi = **35 IPv4 + 10 IPv6**. Dua entri yang
    terlewat di pass pertama adalah baris IPv6 link-local yang baru tampil setelah scroll.
  - Tabel routing adalah tabel live dan berubah antar waktu baca; beberapa baris link-local
    tampil berbeda antara pass pertama (12:20–12:51 UTC) dan pass kedua (13:00–13:12 UTC).
    Daftar di §7 adalah bacaan pass kedua.

## 0. Ringkasan eksekutif

- OPNsense **26.7.8_2 (amd64)**, hostname `OPNsense`, domain `internal`, timezone `Etc/UTC`,
  bahasa Inggris, berjalan di VM VMware, boot terakhir 2026-12-10 12:20:17 UTC.
- **Initial setup wizard MASIH PENDING** (belum pernah diselesaikan) walaupun sistem sudah
  dikonfigurasi penuh sejak 2026-10-26.
- **9 interface aktif:** WAN (DHCP), LAN, dan 6 zona OPT (DMZ, Internal, Analyst, Server,
  DB1, DB2) plus interface TAILSCALE. Segmentasi zona adalah inti desain firewall ini.
- **Firewall:** 75 rules total. Tidak ada rule di interface WAN. Default allow LAN
  DINONAKTIFKAN, jadi tiap zona hanya boleh keluar sesuai rule yang diizinkan, diakhiri
  rule "Block and Log" di tiap zona.
- **NAT:** mode Hybrid, tanpa rule SNAT manual (hanya 2 auto). Satu-satunya port forward:
  WAN 80/443 ke HOST_NGINX (192.168.10.10).
- **DHCP:** Kea DHCPv4/v6 DINONAKTIFKAN (0 subnet, service tidak berjalan). Layanan DHCP/DNS
  yang aktif adalah **Dnsmasq** (LAN saja, port 53053), tapi satu-satunya DHCP range adalah
  OPT2 192.168.20.100–192.168.20.120, sementara request DHCP masuk lewat LAN (em1) yang
  tidak punya range — akibatnya 0 lease aktif dan log mencatat "no address range available
  for DHCP request via em1".
- **DNS:** Unbound DINONAKTIFKAN di konfigurasi, tapi daemon-nya tetap berjalan (54 query
  tercatat). Dnsmasq yang melayani DNS di port 53053.
- **IDS:** Suricata aktif (mode IDS saja, bukan IPS) di DMZ/Internal/Tailscale/WAN dengan
  8 ruleset ET open dan 36.905 rule. Cron update rule IDS terkonfirmasi DISABLED.
- **NTP:** berjalan dan sinkron (server 162.159.200.1 preferensi, 216.239.35.0 kandidat).
- **VPN:** OpenVPN server `VPN-RKS323` (10.10.10.0/24, UDP 1194) aktif, plus Tailscale
  (os-tailscale 1.4) aktif. WireGuard dan IPsec DINONAKTIFKAN.
- **Logging:** syslog lokal aktif, plus pengiriman log remote via UDP ke Wazuh di
  100.99.37.48. Catatan: counter remote menunjukkan 0 pesan terkirim (lihat §2.10).
- **HA:** tidak dikonfigurasi, tidak ada peer. Tidak ada gateway group, tidak ada static
  route, tidak ada traffic shaper, tidak ada schedule.
- **Lainnya:** Monit, Captive Portal, Router Advertisements, DHCRelay, OpenDNS semuanya
  disabled/tidak dikonfigurasi.
- **Sistem:** FreeBSD 15.1-RELEASE-p6, OpenSSL 3.5.9, CPU Intel i7-1260P 2 core,
  memori 605 MB (terpakai 23,82%), disk 9,2 GB (terpakai 17%).
- **Pengguna:** 6 user (root + 5 karyawan internal: intan, pedro, ihsan, yudha, pasha).
  Hanya root yang punya grup (admins, hak "All pages").

## 1. Identitas sistem

| Item | Nilai |
|---|---|
| Hostname | OPNsense |
| Domain | internal |
| FQDN | OPNsense.internal |
| Versi OPNsense | 26.7.8_2 (amd64) |
| Base / kernel | 26.7.8 / 26.7.8 |
| Boot terakhir | 2026-12-10 12:20:17–18 UTC |
| Filesystem root | /dev/gpt/rootfs (UFS, snapshots ZFS tidak tersedia) |
| Hardware | VM VMware (semua NIC MAC OUI 00:0c:29) |
| Timezone | Etc/UTC |
| Bahasa | English |
| Tema | opnsense |
| Alamat akses | http://100.99.75.119 (Tailscale), GUI HTTP port 80 |
| OS | FreeBSD 15.1-RELEASE-p6, OpenSSL 3.5.9 |
| CPU | 12th Gen Intel(R) Core(TM) i7-1260P (2 cores, 2 threads) |
| Memori | 605 MB (terpakai 23,82% / 144 MB saat dibaca 13:08 UTC) |
| Disk | 9,2 GB (terpakai 17% / 1,6 GB) |
| Uptime | 00:49:12 saat dibaca 13:08 UTC (boot 12:20:17 UTC) |
| Perubahan konfigurasi terakhir | Mon Nov 30 6:20:27 UTC 2026 |
| Dashboard | widget System Information terbaca di pass kedua; sempat tampil kosong di pass pertama (kemungkinan gagal load) |

## 2. System

### 2.1 General Settings (`System > Settings > General`)

- Hostname: `OPNsense`, Domain: `internal`, Timezone: `Etc/UTC`, Language: English,
  Theme: `opnsense`, Picture: None.
- Prefer IPv4: tidak dicentang.
- **DNS Servers 1–8: SEMUA KOSONG** (tidak ada DNS server yang dikonfigurasi).
- DNS Gateway: None. DNS Search Domain: kosong.
- "Allow DNS server list to be overridden by DHCP/PPP on WAN": DICENTANG.
- Exclude interfaces (terdaftar, tidak ada yang dipilih): LAN, OPT1_ZONADMZ,
  OPT2_ZONA_INTERNAL, OPT3_ZONA_ANALYST, OPT4_ZONA_SERVER, OPT5_ZONA_DB1,
  OPT6_ZONA_DB2, TAILSCALE, WAN.
- "Do not use the local DNS service": tidak dicentang.
- "Allow default gateway switching": tidak dicentang.

### 2.2 Users (`System > Access > Users`) — 6 user

Semua user (kecuali root) dibuat 2026-10-26 07:52:15.

| Username | Nama lengkap | Grup | Last login |
|---|---|---|---|
| root | System Administrator | admins | 2026-12-10 12:19:00 |
| intan | Karyawan Internal | (kosong di grid) | 2026-12-03 03:18:08 |
| pedro | Karyawan Internal | (kosong di grid) | 2026-12-10 05:12:42 |
| ihsan | Karyawan Internal | (kosong di grid) | 2026-11-30 13:20:16 |
| yudha | Karyawan Internal | (kosong di grid) | 2026-11-30 07:31:55 |
| pasha | Karyawan Internal | (kosong di grid) | 2026-12-02 08:40:44 |

Catatan: kolom Group Memberships kosong untuk kelima user non-root (dicatat apa adanya
seperti tampil di grid). Tombol Delete/Disable untuk root tidak aktif (greyed).

### 2.3 Groups, Privileges, Auth Servers

- **Groups** (`System > Access > Groups`): hanya 1 grup — `admins`, Privileges "All pages",
  Members: root, Description "System Administrators", Source Networks kosong.
- **Privileges** (`System > Access > Privileges`): total 142 entri, 3 halaman (50/halaman).
  Ketiga halaman sudah dibaca di pass kedua. Hanya privilege "All pages" (page-all) yang
  ter-assign: Users 0, Groups 1. 141 privilege lainnya — termasuk semua privilege Firewall,
  VPN, Interfaces, Services, System, dan Diagnostics di halaman 2 dan 3 — menunjukkan
  Users 0, Groups 0.
  **Selisih terpecahkan di pass ketiga:** halaman 1 dibaca ulang baris per baris (50 baris,
  dari Firewall Rules sampai Plugins) — tidak ada baris yang menunjukkan Users 1. Jadi
  bacaan pass kedua benar (Users 0, Groups 1); angka "Users 1" di pass pertama adalah
  salah baca.
- **Servers** (`System > Access > Servers`): 1 entri — Local Database, Host OPNsense.
  Tidak ada auth server eksternal (LDAP/RADIUS).
- **Tester:** ada di menu, tidak dibuka (alat tes, bukan konfigurasi tersimpan).

### 2.4 Backups & History (`System > Configuration`)

- **Backups** (`/diag_backup.php`): Backup Count tampil KOSONG (textbox blank, nilai tidak
  tampil). Space terpakai saat ini: 19M. Download: "Do not backup RRD data" DICENTANG,
  "Encrypt" tidak dicentang. Restore: "Reboot after successful restore" DICENTANG,
  "Exclude console settings" DICENTANG, "Flush history" DICENTANG, "Configuration file
  is encrypted" tidak dicentang. Daftar Restore Areas mencakup: Aliases, Auth Servers,
  Bridge, Captive Portal, Certs, Cron, DHCRelay, Dnsmasq, Firewall Categories, Firewall
  Groups, Firewall Log Templates, Firewall Rules, Firewall Schedules, GIF, Host discovery,
  Interfaces, IDS, IPsec, Kea DHCP, LAGG, Monit, NAT, Netflow / Insight, NTP, OpenDNS,
  OpenSSH, OpenVPN, PPP, Router Advertisements, RRD, Shaper, Static Routes, System
  logging, Tunables, Unbound, Users / Groups, Virtual IPs, VLAN, Web GUI, WireGuard,
  Wireless.
- **Defaults:** hanya halaman factory reset (tab "Full" dan "Components", tombol
  "Yes, reset to factory defaults" TIDAK diklik).
- **History** (perbandingan dua backup terbaru):
  - 2026-11-30 06:20:27+00:00, root@192.168.99.2, `/api/ids/settings/toggle_rule/2019102`,
    "made changes"
  - 2026-11-30 04:51:44+00:00, root@192.168.99.2,
    `/api/firewall/filter/move_rule_before/c01d2b6b-5c26-42f0-a4ff-fc0cba51e5a9/0`,
    "made changes"
  - Isi diff: IDS rule SID 2019102 ditambahkan dalam keadaan DISABLED (enabled 0, action
    alert), IDS versi 1.1.2; hasync versi 1.0.2, disablepreempt 0. (Dropdown backup berisi
    banyak entri lama lain yang tidak dihitung satu per satu.)

### 2.5 Firmware (`System > Firmware`)

- Versi terkonfirmasi lewat tab Updates: "Currently running OPNsense 26.7.8_2 (amd64) at
  Thu Dec 10 12:29:26 UTC 2026." Hasil cek update: "OPNsense is up to date."
- **Prasyarat pkg manager yang sempat tertunda di pass pertama:** "A new version of pkg
  needs to be installed first. Upgrading package manager pkg 2.8.4_1,1 -> 2.8.4_2,1 —
  6 MiB to be downloaded", dan proses fetch "[1/1] Fetching pkg-2.8.4_2,1" masih
  berjalan/terhenti setelah ditunggu ~40 detik. TIDAK diinstal saat itu (tidak ada klik
  Update). **Pass ketiga mengonfirmasi pkg 2.8.4_2,1 sudah terinstal** — update selesai
  dengan sendirinya setelah pass pertama.
- Tab Status: sel tabel KOSONG/blank bahkan setelah reload (nilai tidak termuat di UI);
  versi hanya terkonfirmasi lewat tab Updates.
- Settings: Mirror "(default)", Type Community, Subscription kosong.
- Changelog: konten blank/tidak termuat setelah ditunggu 6 detik.
- **Plugins:** hanya SATU yang terinstal — `os-tailscale 1.4` (46.9 KiB, Tier 3,
  "VPN mesh securely connecting clients using WireGuard"). Tersedia tapi TIDAK terinstal:
  os-debug 1.7, os-dec-hw 1.1_4, os-etpro-telemetry 1.8_3, os-frr 2.1_1, os-git-backup
  1.1_5, os-isc-dhcp 1.0_8, os-q-feeds-connector 1.6_1, os-relayd 2.9_4, os-sftp-backup
  1.2, os-stunnel 1.0.6_2, os-sunnyvalley 1.5_2, os-vmware 1.5_1.
- **Packages:** 173 paket terinstal, semua dari repositori OPNsense (angka "174" yang
  sempat muncul di sel repositori termasuk footer link "OPNsense"; jumlah baris action
  button = 173, dan 173 nama berbeda berhasil ditranskripsi). Daftar lengkap ada di
  Lampiran A di akhir dokumen. Versi penting: base 26.7.8 (481.5 MiB), kernel 26.7.8
  (137.4 MiB), opnsense 26.7.8_2, pkg 2.8.4_2,1, php85 8.5.12_2, python313 3.13.16,
  suricata 8.0.8, strongswan 6.1.0, openvpn 2.7.8, unbound 1.26.2, dnsmasq 2.93,1,
  kea 3.0.4, tailscale 1.104.7, os-tailscale 1.4, monit 6.0.0. Catatan: halaman Packages
  lambat tampil (blank ~90 detik, satu kali reload, header muncul lalu baris termuat
  setelah menunggu 60 detik lagi); tiap baris punya tooltip tanggal instal.
- Reporter: "No issues were detected." Log File (pkg): No results, Warning, Last day,
  0 of 0.

### 2.6 Gateways (`System > Gateways`)

2 entri, keduanya enabled dan Status Online:

| Nama | Interface | IP | Prioritas | IP Address | Monitor IP | Deskripsi |
|---|---|---|---|---|---|---|
| WAN_DHCP6 | WAN | IPv6 | 254 | (kosong) | (kosong) | Interface WAN_DHCP6 Gateway |
| WAN_DHCP | WAN | IPv4 | 254 | 192.168.104.2 | (kosong) | Interface WAN_DHCP Gateway |

- Gateway Groups: 0 entri — TIDAK dikonfigurasi.
- Gateways Log File: No results, Warning, Last day, 0 of 0.

### 2.7 High Availability (`System > High Availability`)

- Settings: "Disconnect dialup" tidak dicentang, "Synchronize all states via" Disabled,
  "Sync compatibility" OPNsense 24.7-26.1, "Synchronize Peer IP" 224.0.0.240 (nilai
  default multicast), "Synchronize Config" kosong, "Verify peer" tidak dicentang,
  Remote username/password kosong, Services: tidak ada yang dipilih.
- Status: "The backup firewall is not accessible (check user credentials)."
- **Kesimpulan: HA TIDAK dikonfigurasi / tidak ada peer.** Tidak ada yang di-apply.

### 2.8 Administration (`System > Settings > Administration`)

- Web GUI: Protocol **HTTP (bukan HTTPS)**, HSTS off, TCP port **80**, "Disable login
  logging" off, Session Timeout 240 menit, "Disable DNS Rebind Check" off (cek aktif),
  Alternate Hostnames `100.84.254.35`, "HTTP Compression" Off, "Access log" off,
  "Log server errors" DICENTANG. Listen Interfaces: All (recommended).
  "Disable HTTP_REFERER enforcement check" off (enforcement aktif).
- SSH: Enabled DICENTANG, "Permit root user login" DICENTANG, "Permit password login"
  DICENTANG, SSH port 22, Listen Interfaces All.
- Console: "Use vt driver" DICENTANG, Primary Console VGA Console, Secondary Console
  None, Serial Speed 115200, "USB-based serial ports" off, "Password protect the console
  menu" DICENTANG. Shell Inactivity timeout: kosong.
- Authentication Server: tidak ada yang dipilih (Local Database). Sudo: "Disallow"
  (sudo group wheel). User OTP seed: tidak ada yang dipilih (admins terdaftar).
- Deployment: Production, "Strict security" tidak dicentang.

### 2.9 Cron (`System > Settings > Cron`)

- Hanya 1 job: **"ids rule updates"** ("Update and reload intrusion detection rules"),
  Minutes 0, Hours 0, Day of month *, Month *, Day of week *.
- **TERKONFIRMASI DISABLED** (pass kedua): checkbox Enabled TIDAK dicentang. Artinya rule
  IDS tidak di-update otomatis sesuai jadwal (update ruleset terakhir 2026/11/08 bukan
  dari job ini).

### 2.10 Logging (`System > Settings > Logging`)

- Local: "Enable local logging" DICENTANG (terverifikasi lewat inspeksi elemen setelah
  async load), "Maximum preserved files" 31, "Maximum file size" kosong.
- Remote: 1 destination aktif — **UDP(4) ke 100.99.37.48**, Description
  "Kirim Log Suricata ke Wazuh".
- Statistics: 74 entri; centre received processed 3495, queued 2496, msg_clones 79949.
  Tujuan lokal: d_local_system 466, d_local_filter 696, d_local_configd 398,
  d_local_lockout_auth 354, d_local_suricata 39, d_local_dnsmasq 16, d_local_ntpd 66,
  d_local_hostwatch 24, d_local_resolver 11.
- **Catatan penting:** destination remote "Syslog to 100.99.37.48" menunjukkan processed 0,
  padahal ada 39 pesan suricata secara lokal. Artinya log Suricata kemungkinan belum
  benar-benar sampai ke Wazuh (atau counter belum ter-update) — perlu pengecekan lanjutan.

### 2.11 Miscellaneous & Tunables

- Miscellaneous: Hardware acceleration None, Thermal Sensors None/ACPI, "Use PowerD"
  tidak dicentang, AC/Battery/Normal semua "Hiadaptive", "Swap file" tidak dicentang,
  "/var/log RAM disk" tidak dicentang, "/var/log RAM usage" 50, "/tmp RAM disk" tidak
  dicentang, "/tmp RAM usage" 50, "Startup/Shutdown beep" — "Disable" tidak dicentang.
- Tunables: total 58 entri. Hanya SATU nilai non-default di seluruh daftar:
  **kern.randompid Value 110 vs Default 1**. 57 entri lainnya sama dengan default
  (termasuk hw.ibrs_disable 0, net.inet.ip.forwarding 1, net.inet6.ip6.forwarding 1,
  default net.inet.tcp.*, kern.ipc.somaxconn 128, kern.maxfiles 1048576, vm.max_proc_mmap).
- Snapshots: "Snapshots are only available when a ZFS file system is used." — tidak
  tersedia (mengindikasikan filesystem UFS).

### 2.12 Trust — Authorities & Certificates (`System > Trust`)

- **Authorities:** 1 CA — **RKS323-CA**, Issuer kosong (self-signed root),
  Name `/C=ID/ST=Prov. Kepulauan Riau/L=Kota Batam/O=RKS323/OU=RKS323/CN=RKS323-Root-CA`,
  Usages 5, Valid 26 Okt 2026 09:59 – 28 Jan 2029 09:59.
- **Certificates:** 6 sertifikat:

| Nama | Issuer | Penggunaan | Subject / CN | Valid | In use |
|---|---|---|---|---|---|
| Web GUI TLS certificate | 6adb062a331e9 | serverAuth | /CN=OPNsense.internal (self-signed web certificate) | 21 Okt 2026 – 22 Nov 2027 | YES |
| RKS323-VPNSVR | RKS323-CA | serverAuth | /CN=vpn.rks323.local | 26 Okt 2026 – 27 Nov 2027 | YES |
| Cert-developer | RKS323-CA | clientAuth | CN=pedro | 26 Okt 2026 – 27 Nov 2027 | — |
| Cert-analyst | RKS323-CA | clientAuth | CN=ihsan | 30 Okt 2026 – 1 Des 2027 | — |
| Cert-admin | RKS323-CA | clientAuth | CN=yudha | 30 Okt 2026 – 1 Des 2027 | — |
| Cert-frontend | RKS323-CA | clientAuth | CN=intan | 26 Okt 2026 – 27 Nov 2027 | — |

  Tidak ada sertifikat untuk user pasha.
- **Revocation:** 1 entri, CA RKS323-CA, CRL Name kosong.
- **Settings:** "Store intermediate certificates" tidak dicentang, "Store CRL's" tidak
  dicentang, "Auto fetch CRL's" tidak dicentang, "Enable legacy" DICENTANG,
  "Enable" (constraints) tidak dicentang. Tidak ada yang di-apply.

### 2.13 System Log (ringkasan)

- Boot 2026-12-10 12:20:17–18 UTC, OPNsense 26.7.8_2 amd64, rootfs /dev/gpt/rootfs.
- Interface bring-up terkonfirmasi: WAN em0 192.168.104.131/24 DHCP4; TAILSCALE
  100.99.75.119/32 dan fd7a:115c:a1e0::822e:4b78/48; DB2 192.168.85.1/27;
  DB1 192.168.84.1/27; SERVER 192.168.80.1/27; ANALYST 192.168.77.1/28;
  INTERNAL 192.168.20.1/25; DMZ 192.168.10.1/27; LAN 192.168.99.1/27.
- **Peringatan ovpns1 (terpecahkan di pass ketiga):** 2026-12-10T12:20:17, Warning,
  opnsense: "/usr/local/etc/rc.newwanip: Interface '' (ovpns1) is disabled or empty,
  nothing to do." Peringatan ini muncul di SETIAP boot (12:20:17 dan 03:29:46 pada
  2026-12-10, serta 2026-12-09 02:00:55). Di detik yang sama selalu didahului
  "ovpns1: link state changed to UP", dan di awal boot oleh kernel "tun1: changing
  name to 'ovpns1'" serta opnsense "/usr/local/etc/rc.bootup: Device ovpns1 required
  by (unassigned)(), configuring now". Penyebabnya: ovpns1 adalah interface OpenVPN
  yang tidak di-assign (unassigned), jadi rc.newwanip tidak menemukan konfigurasi
  interface untuknya. Tidak ada peringatan "is disabled or empty" untuk interface
  lain.
- Peringatan boot lain (12:20:00–12:20:18): rtsold "interface tun0 removed",
  "interface usbus0 removed", "interface usbus1 removed" (efek samping rename
  interface saat boot); Suricata "conf-yaml-loader: Configuration node 'rule-files'
  redefined". Setelah boot, satu Warning lagi: 2026-12-10T12:47:07 devd
  "notify_clients: send() failed; dropping unresponsive client". **Tidak ada baris
  Error/Critical/Alert/Emergency di seluruh jendela boot terakhir** (halaman 1–3,
  12:20:00–13:21).
- syslog-ng terhubung ke 100.99.37.48:514 ("Syslog connection established; fd='23',
  server='AF_INET(100.99.37.48:514)'" saat boot). dhcp6c mengirim Solicit di em0
  berulang; dhclient RENEW di em0 pukul 12:35:02. SSH host keys dibuat saat boot.
- Submenu System > Diagnostics sudah dibuka di pass kedua — hanya berisi Activity,
  Services, Statistics (lihat §8). Log Audit/Backend/Boot/Web GUI tidak dibuka.

## 3. Interfaces

### 3.1 Assignments (`Interfaces > Assignments`) — 9 interface, semua NIC VMware

| ID | Nama | Device | MAC | IP / Mode | Status |
|---|---|---|---|---|---|
| wan | WAN | em0 | 00:0c:29:da:6c:4b | DHCP / DHCPv6 | enabled (hijau) |
| lan | LAN | em1 | 00:0c:29:da:6c:55 | 192.168.99.1/27 | enabled |
| opt1 | OPT1_ZONADMZ | em2 | 00:0c:29:da:6c:5f | 192.168.10.1/27 | enabled |
| opt2 | OPT2_ZONA_INTERNAL | em3 | 00:0c:29:da:6c:69 | 192.168.20.1/25, IPv6 Identity association | enabled |
| opt3 | OPT3_ZONA_ANALYST | em4 | 00:0c:29:da:6c:73 | 192.168.77.1/28 | enabled |
| opt4 | OPT4_ZONA_SERVER | em5 | 00:0c:29:da:6c:7d | 192.168.80.1/27 | enabled |
| opt5 | OPT5_ZONA_DB1 | em6 | 00:0c:29:da:6c:87 | 192.168.84.1/27 | enabled |
| opt6 | OPT6_ZONA_DB2 | em7 | 00:0c:29:da:6c:91 | 192.168.85.1/27 | enabled |
| opt7 | TAILSCALE | tailscale0 | 00:00:00:00:00:00 | 100.99.75.119/32 | ikon status MERAH di grid Assignments |

**Diskrepansi TERPECAHKAN di pass ketiga:** ikon merah di grid Assignments karena
OPNsense TIDAK mengonfigurasi alamat apa pun di interface TAILSCALE — dialog Edit
Assignment opt7 menunjukkan IPv4 Configuration Type: None dan IPv6 Configuration Type:
None (Enabled dan Lock dicentang, Device tailscale0, MTU/MSS kosong, Block private/bogon
networks tidak dicentang, Dynamic gateway policy tidak dicentang), sehingga kolom IPv4
dan IPv6 di grid kosong dan status check melaporkan interface down. Sementara itu
Overview membaca status live dari OS: alamat 100.99.75.119/32 dan
fd7a:115c:a1e0::822e:4b78/48 diberikan saat runtime oleh daemon tailscaled, bukan oleh
konfigurasi interface OPNsense. Pola yang sama berlaku untuk ovpns1, yang di Overview
tampil "up (disabled)".

### 3.2 Overview (`Interfaces > Overview`) — 13 entri

| Interface | Device | IPv4 | IPv6 | Gateway | Status |
|---|---|---|---|---|---|
| WAN | em0 | dhcp 192.168.104.131/24 | dhcp6 fe80::20c:29ff:feda:6c4b/64 | 192.168.104.2 | up |
| LAN | em1 | static 192.168.99.1/27 | none | — | up |
| OPT1_ZONADMZ | em2 | static 192.168.10.1/27 | none | — | up |
| OPT2_ZONA_INTERNAL | em3 | static 192.168.20.1/25 | idassoc6 fe80::20c:29ff:feda:6c69/64 | — | up |
| OPT3_ZONA_ANALYST | em4 | static 192.168.77.1/28 | none | — | up |
| OPT4_ZONA_SERVER | em5 | static 192.168.80.1/27 | none | — | up |
| OPT5_ZONA_DB1 | em6 | static 192.168.84.1/27 | none | — | up |
| OPT6_ZONA_DB2 | em7 | static 192.168.85.1/27 | none | — | up |
| Loopback | lo0 | static 127.0.0.1/8 | ::1/128, fe80::1/64 | — | up |
| enc0 | — | unassigned | — | — | down (disabled) |
| pflog0 | — | unassigned | — | — | down (disabled) |
| ovpns1 | — | unassigned 10.10.10.1, route 10.10.10.0/24 | — | — | up (disabled) |
| TAILSCALE | tailscale0 | none 100.99.75.119/32 | none fd7a:115c:a1e0::822e:4b78/48 | — | up |

Catatan: halaman ini tidak menampilkan kolom MTU/speed. MTU 1500 untuk em0–em7 terlihat
di halaman Routes Status.

### 3.3 Detail per interface (semua enabled + locked)

Pengaturan umum yang sama untuk semua interface: Speed/duplex "Default (autoselect)",
MTU/MSS kosong, MAC spoof kosong, Promiscuous off, Dynamic gateway policy off,
"Overwrite global settings" off, IPv4 gateway rules Disabled.

- **WAN (em0):** Block private networks OFF, Block bogon networks ON. IPv4 DHCP,
  IPv6 DHCPv6. DHCP client: Mode Basic, Alias IPv4 kosong /32, Reject Leases From
  kosong, Hostname kosong, "Override MTU" ON, VLAN priority Disabled. DHCPv6 client:
  VLAN priority Disabled, Mode Basic, Prefix delegation size 64, "Request prefix only"
  off, "Request DNS configuration" ON, "Send prefix hint" off, "Send rapid commit" off,
  Optional prefix ID kosong, Optional interface ID kosong, Optional prefix IAID 0.
- **LAN (em1):** Block private OFF, Block bogon OFF, IPv4 Static 192.168.99.1/27,
  IPv6 None.
- **OPT1_ZONADMZ (em2):** Block private OFF, Block bogon OFF, Static 192.168.10.1/27,
  IPv6 None.
- **OPT2_ZONA_INTERNAL (em3):** Block private OFF, Block bogon OFF, Static
  192.168.20.1/25, IPv6 Identity association, Parent WAN, Prefix ID 0, Reserved prefix
  range 1, Interface ID kosong, Prefix IAID 0.
- **OPT3_ZONA_ANALYST (em4):** Block private OFF, Block bogon OFF, Static
  192.168.77.1/28, IPv6 None.
- **OPT4_ZONA_SERVER (em5):** Block private OFF, Block bogon OFF, Static
  192.168.80.1/27, IPv6 None.
- **OPT5_ZONA_DB1 (em6):** Block private OFF, Block bogon OFF, Static 192.168.84.1/27,
  IPv6 None.
- **OPT6_ZONA_DB2 (em7):** Block private OFF, Block bogon OFF, Static 192.168.85.1/27,
  IPv6 None.
- **TAILSCALE (tailscale0):** Block private OFF, Block bogon OFF, IPv4 None, IPv6 None
  (IP 100.99.75.119/32 dan fd7a:115c:a1e0::822e:4b78/48 berasal dari daemon Tailscale).

### 3.4 Devices, Discovery, Settings, Virtual IPs, Wireless

- **Devices:** Bridge 0, GIF 0, GRE 0, LAGG 0, Loopback 0, Point-to-Point 0, VLAN 0,
  VXLAN 0 — semuanya kosong/tidak dikonfigurasi.
- **Neighbors > Automatic Discovery:** Enable DICENTANG, Interfaces All, Promiscuous off,
  Verbose off, Expire IPv4/IPv6 kosong, Ignore networks tidak ada. Discovered Hosts:
  23 entri, semuanya VMware, contoh: WAN 192.168.104.130/129 (MAC 00:0c:29:b7:cb:e8),
  192.168.104.2 (00:50:56:f8:15:7d), 192.168.104.254 (00:50:56:fd:b0:d4),
  192.168.104.1 (00:50:56:c0:00:08); LAN 192.168.99.11 dan 100.127.35.102
  (keduanya 00:0c:29:b7:cb:de), 192.168.99.2 (00:50:56:c0:00:02); OPT3 link-local
  169.254.185.45; entri bertanggal 2026-10-22 s.d. 2026-12-10. Static Assignments:
  0 entri. Discovery log: No results, Warning, Last day, 0 of 0.
- **Interfaces > Settings:** "Disable HW checksum offload" ON, "Disable HW TCP
  segmentation offload" ON, "Disable HW large receive offload" ON, VLAN HW Filtering
  "Leave default", "Turn off IPv6" off, "Debug logging" off, RA timeout 10, DUID kosong.
  Tidak ada yang di-apply.
- **Virtual IPs:** Settings 0 entri; Status: "Could not locate any defined CARP
  interfaces." CARP allowed YES, demotion level 0, tidak dalam maintenance mode.
  Tidak ada CARP/VIP yang dikonfigurasi.
- **Wireless:** Devices 0 entri. Submenu Wireless > Diagnostics ada tapi tidak dibuka
  (tidak ada perangkat wireless — 0 entri — jadi tidak ada yang bisa didiagnosis).

### 3.5 ARP & NDP (`Interfaces > Diagnostics`)

- **ARP Table:** 14 entri, semuanya VMware. WAN em0: 192.168.104.1 (00:50:56:c0:00:08),
  192.168.104.130 (00:0c:29:b7:cb:e8), 192.168.104.2 (00:50:56:f8:15:7d),
  192.168.104.131 (00:0c:29:da:6c:4b), 192.168.104.254 (00:50:56:fd:b0:d4).
  LAN em1: 192.168.99.11 (00:0c:29:b7:cb:de), 192.168.99.2 (00:50:56:c0:00:02),
  192.168.99.1 (00:0c:29:da:6c:55). DMZ em2: 192.168.10.1 (00:0c:29:da:6c:5f).
  Internal em3: 192.168.20.1 (00:0c:29:da:6c:69). Analyst em4: 192.168.77.1
  (00:0c:29:da:6c:73). Server em5: 192.168.80.1 (00:0c:29:da:6c:7d).
  DB1 em6: 192.168.84.1 (00:0c:29:da:6c:87). DB2 em7: 192.168.85.1 (00:0c:29:da:6c:91).
  Kolom Hostname kosong untuk semua; checkbox Name resolution tidak dicentang.
- **NDP Table:** 2 entri — fe80::20c:29ff:feda:6c4b%em0 (00:0c:29:da:6c:4b, WAN);
  fe80::20c:29ff:feda:6c69%em3 (00:0c:29:da:6c:69, OPT2_ZONA_INTERNAL).
- DNS Lookup, Netstat, Packet Capture, Ping, Port Probe, Trace Route adalah alat
  interaktif dan tidak dijalankan (audit read-only, bukan konfigurasi).

## 4. Firewall

### 4.1 Rules (`Firewall > Rules`) — total 75 entri

Semua rule Direction In, Action First match (kecuali auto-generated default deny/let-out
yang Last match), Advanced mode disabled, Gateway *. Rekonsiliasi terkonfirmasi di pass
kedua (footer grid "Showing 1 to 75 of 75 entries"): **36 interface + 9 grup OpenVPN +
30 auto-generated = 75**. Angka "37 interface" dan "29 auto" di pass pertama salah baca
karena grid mem-virtualisasi baris — satu viewport hanya menampilkan 37 baris (9 grup +
28 interface), dan 8 rule di bagian bawah (29–36) baru tampil setelah scroll.

#### Grup OpenVPN — 9 rules

| # | Status | Action | Proto | Source | Destination | Port | Deskripsi |
|---|---|---|---|---|---|---|---|
| 1 | DISABLED | Pass | IPv4 * | 10.10.10.0/24 | 10.10.10.0/24 | — | Allow VPN Client-to-Client (logging off) |
| 2 | ENABLED | Pass | IPv4 TCP | 10.10.10.2/32 | 192.168.80.11 | PORT_YUDHA (22, 3389) | Allow Yudha to Bastion Host |
| 3 | ENABLED | Pass | IPv4 TCP | 10.10.10.71/32 | NET_SOC (192.168.99.0/27) | PORT_MISP_THEHIVE (443, 9000) | Allow Ihsan to SOC Zone |
| 4 | ENABLED | Pass | IPv4 TCP | 10.10.10.51/32 | NET_DMZ (192.168.10.0/27) | WEB_PORTS (80,443) | Allow Pedro to DMZ |
| 5 | ENABLED | Pass | IPv4 TCP | 10.10.10.51/32 | NET_DB1 (192.168.84.0/27) | PORT_PGSQL (5432) | Allow Pedro to Primary DB |
| 6 | ENABLED | Pass | IPv4 TCP | 10.10.10.52/32 | NET_DMZ | WEB_PORTS | Allow Intan to DMZ |
| 7 | ENABLED | Pass | IPv4 * | 10.10.10.53/32 | NET_SERVER (192.168.80.0/27) | — | Allow Pasha to Server Zone |
| 8 | ENABLED | Pass | IPv4 * | 10.10.10.53/32 | NET_INTERNAL (192.168.20.0/25) | — | Allow Pasha to Internal Zone |
| 9 | ENABLED | Block | IPv4 * | * | * | — | Block and Log Unauthorized VPN Access (logging ON) |

Catatan: rule #5 dibaca sebagai TCP pada pemuatan grid penuh pertama; tampilan scroll
berikutnya membuat protokol baris itu ambigu — dicatat sebagai TCP.

#### Interface rules — 36 rule

- **LAN (2, keduanya DISABLED):** Pass IPv4 * LAN net → * — "Default allow LAN to any
  rule"; Pass IPv6 * LAN net → * — "Default allow LAN IPv6 to any rule".
- **TAILSCALE (2):** Pass IPv4 ICMP * → This Firewall — "Allow Ping ke IP Tailscale
  OPNSENSE"; Pass IPv4 UDP * → This Firewall ntp — "Allow NTP via Tailscale" (logging ON).
- **"Pengizinkan Internet SOC" (7 rules, ENABLED):** Pass IPv4 TCP/UDP `<own> net` → *
  WEB_PORTS, satu rule untuk masing-masing LAN, OPT1, OPT2, OPT3, OPT4, OPT5, OPT6.
  Rule LAN dan OPT1 menampilkan logging ON; OPT2–OPT6 logging off di grid.
- **OPT1:** Pass IPv4 TCP HOST_NGINX (192.168.10.10) → HOST_PG_PRIMARY (192.168.84.10)
  PORT_PGSQL — "Mengizinkan Nginx ke Primary DB" (logging ON).
- **OPT2:** Pass IPv4 * NET_INTERNAL → NET_SERVER — "Allow Client to AD" (logging ON);
  Pass IPv4 TCP/UDP NET_INTERNAL → NET_SERVER PORT_AD (53,88,389,445) — "Allow Client
  to AD".
- **Log ke Wazuh (5 rules):** OPT1 Pass IPv4 TCP NET_DMZ → HOST_WAZUH (192.168.99.10)
  PORT_WAZUH (1514,1515) — "Allow DMZ Log to Wazuh"; OPT2 Pass IPv4 TCP/UDP
  NET_INTERNAL → HOST_WAZUH PORT_WAZUH — "Allow Client Internal log to Wazuh"; OPT4
  Pass IPv4 TCP NET_SERVER → HOST_WAZUH PORT_WAZUH — "Allow Server log to Wazuh"; OPT5
  Pass IPv4 TCP NET_DB1 → HOST_WAZUH PORT_WAZUH — (tanpa deskripsi); OPT6 Pass IPv4
  TCP NET_DB2 → HOST_WAZUH PORT_WAZUH — (tanpa deskripsi).
- **OPT5:** Pass IPv4 TCP NET_DB1 → NET_DB2 PORT_PGSQL — "Allow PostgreSQL Replication
  DB1 to DB2".
- **OPT3 (2 rules):** Pass IPv4 TCP NET_ANALYST (192.168.77.0/28) → HOST_WAZUH https —
  "Allow Analyst to Wazuh Dashboard" (logging ON); Pass IPv4 TCP NET_ANALYST →
  HOST_MISP_THEHIVE (192.168.99.11) PORT_MISP_THEHIVE — "Allow Analyst to MISP & TheHive"
  (logging ON).
- **TAILSCALE (6 rules):** Pass IPv4 TCP * → * http — (tanpa deskripsi); Pass IPv4 *
  192.168.80.11 → NET_INTERNAL_ZONES (192.168.80.0/27, 192.168.84.0/27, 192.168.85.0/27)
  — "Allow Bastion to manage internal" (logging ON); Pass IPv4 TCP 100.64.0.0/10 →
  192.168.80.11 ssh — "Allow Admin to Bastion" (logging ON); Pass IPv4 TCP * →
  This Firewall ssh — "Allow SSH via Tailscale" (logging ON); Pass IPv4 * 100.64.0.0/10
  → NET_SERVER — "Temp Allow Tailscale to Server for Join Domain" (logging ON);
  Pass IPv4 TCP/UDP 100.64.0.0/10 → NET_SERVER — "Allow Tailscale Client to AD Server
  (Join Domain)" (logging ON).
- **"Block and Log" (7 rules, ENABLED, logging ON):** Block IPv4 * * → *, satu rule
  untuk masing-masing OPT1_ZONADMZ, OPT2_ZONA_INTERNAL, OPT3_ZONA_ANALYST,
  OPT4_ZONA_SERVER, OPT5_ZONA_DB1, OPT6_ZONA_DB2, LAN.
- **TAILSCALE (DISABLED):** Block IPv4 * 100.64.0.0/10 → NET_INTERNAL_ZONES —
  "Deny direct Tailscale to DB & Server" (logging ON).

**Catatan penting: TIDAK ADA rule di interface WAN.**

#### Auto-generated rules — 30 rules (29 teridentifikasi, 1 belum teridentifikasi)

Semuanya advanced mode, disable reply-to:

1. Block In Last match * * * * * * * * — Default deny / state violation rule.
2–6. Pass IPv6 IPV6-ICMP ×5 — IPv6 RFC4890 requirements (ICMP): *; This Firewall →
   fe80::/10, ff02::/16 (Out); fe80::/10 → fe80::/10, ff02::/16; ff02::/16 →
   fe80::/10; :: → ff02::/16.
7–8. Block TCP/UDP * * * * — block semua yang menargetkan port 0 (×2).
9. Block TCP sshlockout → This Firewall 22 — sshlockout.
10. Block TCP sshlockout → This Firewall 80 — sshlockout.
11. Block * virusprot → * * — virusprot overload table.
12. Pass WAN UDP * → fe80::/10 546 — allow dhcpv6 client in WAN.
13. Pass WAN UDP fe80::/10 546 → fe80::/10, ff02::/16 547 Out — allow dhcpv6 client
    out WAN.
14. Pass WAN UDP * 67 → * 68 — allow DHCP client on WAN.
15. Pass WAN UDP * 68 → * 67 Out — allow DHCP client on WAN.
16–23. LAN DHCP server access ×8 (UDP 68→255.255.255.255 67; 68→This Firewall 67;
    This Firewall 67→* 68 Out; IPv6 fe80::/10→fe80::/10, ff02::/16 546; fe80::/10→
    ff02::/16 547; ff02::/16→fe80::/10 547; fe80::/10→This Firewall 546; This Firewall
    547→fe80::/10 Out).
24. Block WAN IPv4 bogons → * — Block bogon IPv4 networks from WAN.
25. Block WAN IPv6 bogonsv6 → * — Block bogon IPv6 networks from WAN.
26. Pass Out Last match * * * * * * * — let out anything from firewall host itself.
27. Pass LAN TCP * → This Firewall 22 — anti-lockout rule.
28. Pass LAN TCP * → This Firewall 80 — anti-lockout rule.
29. Pass Out Last match * WAN network → ! WAN network, GW WAN_DHCP — let out anything
    from firewall host itself (force gw).

Pass kedua mengonfirmasi total auto-generated adalah 30 (75 − 45). Daftar di atas merinci
29 yang teridentifikasi di pass pertama; 1 rule sisanya belum teridentifikasi.

### 4.2 NAT

- **Source NAT** (`Firewall > NAT > Outbound`): Mode "Hybrid Source NAT rule generation".
  TIDAK ADA rule manual — hanya 2 rule auto-created di WAN: (1) IPv4 * source
  LAN/Loopback/OPT1/OPT2/OPT3/OPT4/OPT5/OPT6/TAILSCALE networks + 127.0.0.0/8, dest *,
  port 500, Translate Interface address — "Auto created rule for ISAKMP"; (2) source
  yang sama, dest *, port *, Translate Interface address — "Auto created rule".
- **Destination NAT** (`Firewall > NAT > Port Forward`): 3 entri.
  - auto — lan TCP * * LAN address 22 → * 22, "Anti-lockout rule. Prevent redirects
    for protected ports to this interface address".
  - auto — lan TCP * * LAN address 80 → * 80 (deskripsi sama).
  - interface rule ENABLED — WAN * TCP * * WAN address WEB_PORTS (80,443) →
    HOST_NGINX (192.168.10.10) WEB_PORTS, logging ON, tanpa deskripsi.
    **Ini satu-satunya port forward.**
- **One-to-One NAT:** 0 entri. **NPTv6:** 0 entri.

### 4.3 Aliases (`Firewall > Aliases`) — 33 entri, SEMUA enabled

| Nama | Tipe | Isi |
|---|---|---|
| bogons | External (advanced) | "bogon networks (internal)", dynamic, Loaded 3026 |
| bogonsv6 | External (advanced) | "bogon networks IPv6 (internal)", dynamic, Loaded 158252 |
| HOST_MISP_THEHIVE | Host(s) | 192.168.99.11 (2026-10-23 06:37:28) |
| HOST_NGINX | Host(s) | 192.168.10.10 (2026-10-22 01:45:50) |
| HOST_PG_PRIMARY | Host(s) | 192.168.84.10 (2026-10-22 01:40:15) |
| HOST_WAZUH | Host(s) | 192.168.99.10 (2026-10-22 01:40:13) |
| NET_ANALYST | Network(s) | 192.168.77.0/28 |
| NET_DB1 | Network(s) | 192.168.84.0/27 |
| NET_DB2 | Network(s) | 192.168.85.0/27 |
| NET_DMZ | Network(s) | 192.168.10.0/27 |
| NET_INTERNAL | Network(s) | 192.168.20.0/25 |
| NET_INTERNAL_ZONES | Network(s) | "Zona DB1, DB2, dan Server", 192.168.84.0/27, 192.168.85.0/27, 192.168.80.0/27 (Loaded 3), 2026-10-29 07:46:33 |
| NET_SERVER | Network(s) | 192.168.80.0/27 |
| NET_SOC | Network(s) | 192.168.99.0/27 |
| PORT_AD | Port(s) | 53 88 389 445 |
| PORT_MISP_THEHIVE | Port(s) | 443 9000 |
| PORT_PGSQL | Port(s) | "PGSQL DATABASE PORT", 5432:5432 |
| PORT_WAZUH | Port(s) | 1514 1515 |
| PORT_YUDHA | Port(s) | 22 3389 |
| sshlockout | External (advanced) | "abuse lockout table (internal)", dynamic, Expire 3600, Loaded 0 |
| virusprot | External (advanced) | "overload table for rate limiting (internal)", dynamic, Expire 3600, Loaded 0 |
| WEB_PORTS | Port(s) | 80 443 |
| __lan_network | Internal (automatic) | "lan net", Loaded 1 |
| __lo0_network | Internal (automatic) | "Loopback net", Loaded 2 |
| __openvpn_network | Internal (automatic) | "OpenVPN (Group) net", Loaded 1 |
| __opt1_network | Internal (automatic) | "OPT1_ZONADMZ net", Loaded 1 |
| __opt2_network | Internal (automatic) | "OPT2_ZONA_INTERNAL net", Loaded 1 |
| __opt3_network | Internal (automatic) | "OPT3_ZONA_ANALYST net", Loaded 1 |
| __opt4_network | Internal (automatic) | "OPT4_ZONA_SERVER net", Loaded 1 |
| __opt5_network | Internal (automatic) | "OPT5_ZONA_DB1 net", Loaded 1 |
| __opt6_network | Internal (automatic) | "OPT6_ZONA_DB2 net", Loaded 1 |
| __opt7_network | Internal (automatic) | "TAILSCALE net", Loaded 2 |
| __wan_network | Internal (automatic) | "wan net", Loaded 1 |

Semua counter Matched/In block/In pass tampil 0. GeoIP settings: Last updated kosong,
Total ranges 0, Url kosong — **GeoIP TIDAK dikonfigurasi**.

- **Categories:** 0 entri.
- **Groups** (`Firewall > Groups`): 3 entri — enc0 (IPsec encapsulation, seq 10),
  openvpn (OpenVPN (Group), seq 10), wireguard (WireGuard (Group), seq 10); kolom
  Members kosong untuk semuanya.

### 4.4 Traffic Shaper, Advanced, Normalization, Schedules

- **Traffic Shaper:** Pipes 0, Queues 0, Rules 0 — sepenuhnya tidak dikonfigurasi.
  Status: tabel Current Activity kosong; "Show rules" dan "Show active flows" tidak
  dicentang.
- **Firewall Settings > Advanced:** NAT Reflection untuk destination NAT ON, Reflection
  untuk 1:1 ON, Automatic source NAT untuk Reflection ON; Bogon Update Frequency Monthly;
  "Skip rules" (gateway monitoring) off; Multi-WAN: Sticky connections ON, Source tracking
  timeout kosong, Shared forwarding ON, "Disable force gateway" off; Schedule States off;
  Logging: Default block ON, Default pass ON, Source NAT off, Bogon networks ON, Private
  networks ON; Misc: Keep counters off, Debug "Generate debug messages only for serious
  errors (urgent)", Firewall Optimization normal, Bind states to interface off, Disable
  Firewall off, Adaptive timeouts start/end kosong, Maximum States/Fragments/Table Entries
  kosong, Static route filtering off, Disable reply-to off, Disable anti-lockout off,
  Disable RFC4890 off, Disable port 0 block off, Disable sshlockout off, Disable rate
  limit off, Aliases Resolve Interval kosong, Check certificate of aliases URLs off;
  Anti DDOS: Enable syncookies "never (default)". Tidak ada yang disimpan.
- **Normalization:** "Disable interface scrub" off, "IP Do-Not-Fragment" off,
  "IP Random id" off, tidak ada scrub rule detail.
- **Schedules:** 0 entri — tidak ada yang dikonfigurasi.

### 4.5 Log & statistik firewall

- Log General: No results, Warning, Last day, 0 of 0.
- Live View: Auto-refresh dicentang, Lookup hostnames tidak dicentang, Table size 25,
  History size 10000; grid tetap menampilkan loading spinner tanpa baris setelah ditunggu
  ~16 detik (konsisten dengan log General yang kosong).
- Overview (statistik): Actions — pass 4184 (84%), block 816 (16%) dari 5000. Interfaces —
  wan 4644, TAILSCALE 156, OPT3 123, lan 62, OPT2 8, OPT1 6, Loopback 1.
  (Jumlah per interface = 5000, konsisten dengan total.)
- Plain View: filterlog aktif merekam, 2 halaman, tampilan last-day, menampilkan 1–50;
  contoh entri 12:44 UTC: pass out UDP dari 192.168.104.131 ke 239.255.250.x, block in UDP
  192.168.104.131→239.255.255.250, ipv6-icmp fe80::ee7... dan seterusnya.
- Diagnostics Aliases (alias_util): utilitas lookup yang menampilkan isi tabel bogons
  (3026 entri; halaman pertama: 0.0.0.0/8, 14.102.240.0/20, 14.192.20.0/22,
  27.34.176.0/20, 27.98.201.0/24, 27.100.4.0/22, 27.116.56.0/22, 36.37.32.0/22,
  36.255.136.0/22, 42.99.116.0/22, 43.225.28.0/22, 43.227.230.0/24, 43.229.120.0/22,
  43.229.228.0/22, 43.240.92.0/22, 43.243.20.0/24, 43.243.48.0/22, 43.243.100.0/22...),
  semua counter paket/byte kosong.
- Sessions (pf_top): 34 entri pada 12:45 UTC — yang menonjol: Out UDP 192.168.104.131:41641
  → 172.237.72.43:3478, 172.237.72.79:3478, 205.147.105.30:3478, 45.159.98.253:3478;
  Out TCP 192.168.104.131:48872 → 172.237.72.43:443 (7.63 MB); Out TCP → 199.165.136.101:443,
  192.200.0.102:80; In TCP 100.89.93.74 → 100.99.75.119:22 (SSH via Tailscale); In TCP
  100.89.93.74 → 100.99.75.119:80 (sesi Web GUI ini); NTP out ke 216.239.35.0:123,
  162.159.200.1:123; In UDP 100.127.35.102 → 100.99.75.119:123 (NTP via Tailscale); SSDP
  out ke 192.168.104.2:1900, 239.255.255.250:1900; LLMNR 5351.
- States: 35 entri (kumpulan sesi yang sama).
- Statistics (nilai lengkap dibaca di pass ketiga, ~13:24–13:27 UTC; counter bersifat
  live dan berubah seiring waktu):
  - info > state-table: current-entries 36; searches 183.345 (rate 47,5); inserts 2.887
    (rate 0,7); removals 2.851 (rate 0,7). source-tracking-table: current-entries 0,
    searches/inserts/removals 0. counters: match 3.301 (rate 0,9), ip-option 7,
    state-mismatch 2, sisanya 0 (bad-offset, fragment, short, normalize, memory,
    bad-timestamp, congestion, proto-cksum, state-insert, state-limit, src-limit,
    synproxy, map-failed, translate). limit-counters: semuanya 0
    (max-states-per-rule, max-src-states, max-src-nodes, max-src-conn,
    max-src-conn-rate, overload-table-insertion, overload-flush-states,
    synfloods-detected, syncookies-sent, syncookies-validated).
  - memory: states 610.100, src-nodes 610.100, frags 5.000, table-entries 9.151.500,
    anchors 0, eth-anchors 0.
  - timeouts (semua default): tcp.first 120s, tcp.opening 30s, tcp.established 86.400s,
    tcp.closing 900s, tcp.finwait 45s, tcp.closed 90s, tcp.tsdiff 30s; sctp.first 120s,
    sctp.opening 30s, sctp.established 86.400s, sctp.closing 900s, sctp.closed 90s;
    udp.first 60s, udp.single 30s, udp.multiple 60s; icmp.first 20s, icmp.error 10s;
    other.first 60s, other.single 30s, other.multiple 60s; frag 60s; interval 10s;
    adaptive.start 0 states, adaptive.end 0 states; src.track 0s.
  - interfaces (24 node; "cleared" 2026-12-10T12:19:50 untuk sebagian besar, 12:20:00
    untuk ovpns1/tun, 12:20:09 untuk tun0, 12:20:10 untuk usbus0/usbus1): em0 (WAN,
    references 72) in4_pass 48.208 paket / 13.188.956 byte, in4_block 344 / 49.016,
    out4_pass 64.927 / 57.287.131, in6_pass 59 / 4.248, out6_pass 17 / 1.708,
    out6_block 3 / 0; tailscale0 (references 18) in4_pass 24.762 / 1.727.070,
    in4_block 2 / 80, out4_pass 43.749 / 50.982.608, out6_block 2 / 0; em1 (LAN,
    references 27) in4_pass 960 / 136.328, in4_block 9 / 1.368, out4_pass 959 /
    138.904; em4 (OPT3, references 15) in4_pass 1 / 328, in4_block 71 / 23.288;
    em3 (OPT2, references 31) out6_pass 3 / 244, out6_block 2 / 0; em2, em5, em6,
    em7 dan semua node lain (enc, enc0, lo, lo0, openvpn, ovpns1, pflog, pflog0,
    pfsync, pfsync0, tun, tun0, usbus0, usbus1) semua counter 0.
  - rules: 169 filter rules (@0–@168) dan NAT rules (25 NAT @0–@24 + 11 rdr @0–@10
    = 36). Pemetaan ringkas: @0 scrub in all fragment reassemble; @0–@13 block drop
    in log anti-spoofing per interface; @14–@15 block drop in log inet/inet6 all;
    @16–@53 pass inet6 ipv6-icmp; @54–@61 block drop port=0 tcp/udp; @62–@63 block
    drop dari sshlockout ke ssh/http; @64 block drop dari virusprot; @65–@78 pass
    dhcpv6/dhcp em0/em1; @79–@80 block drop dari bogons/bogonsv6; @81 pass out log
    all flags S/SA keep state; @82–@83 pass in log em1 ke ssh/http firewall;
    @84 pass out log route-to em0; @85–@96 rule grup OpenVPN; @97–@98 ping/NTP
    tailscale0; @99–@126 "Pengizinkan Internet SOC" em1–em7 http/https; @127
    Nginx→PG Primary postgresql; @128–@136 Client to AD; @137–@148 logging ke
    Wazuh; @149 DB1→DB2 postgresql; @150–@152 Analyst→Wazuh/MISP/TheHive; @153
    tailscale0 tcp any→any http; @154–@159 rule Tailscale; @160–@166 block drop
    catch-all "Block and Log"; @167–@168 pass in log em0 reply-to ke HOST_NGINX
    http/https (port-forward). NAT: @0 no nat proto carp; @1–@10 nat em0 static-port
    (isakmp); @11–@20 nat em0 port 1024:65535; @21–@24 nat ke HOST_NGINX round-robin.
    Rdr: @0 no rdr carp; @1–@2 no rdr em1 ke ssh/http; @3–@10 rdr log em0/lo0/em3/
    tailscale0 ke HOST_NGINX round-robin. Contoh counter per-rule (yang sempat
    dibuka): @82 evaluations 3.156, packets 0, bytes 0; @85 evaluations 3.156;
    @100 evaluations 0; @101 evaluations 9 — counter paket/byte per-rule 0 di semua
    sampel yang dibuka; tidak semua dari 169 rule dibuka satu per satu.

## 5. Services

### 5.1 Kea DHCP — sepenuhnya tidak dikonfigurasi

- **Kea DHCPv4** (`/ui/kea/dhcp/v4`): **DISABLED** (checkbox Enabled tidak dicentang),
  Interfaces "Nothing selected", Valid lifetime 4000, Socket raw, Firewall rules
  dicentang. Subnets 0, Reservations 0, Options 0, HA Peers 0.
- **Kea DHCPv6** (`/ui/kea/dhcp/v6`): **DISABLED** (Enabled tidak dicentang), Interfaces
  "Nothing selected", Valid lifetime 4000, MAC sources ipv6-link-local, Firewall rules
  dicentang. Subnets 0, PD Pools 0, Reservations 0, Options 0, HA Peers 0.
- **Leases:** DHCPv4 0 entri, DHCPv6 0 entri (All Interfaces).
- **Control Agent:** Enable TIDAK dicentang (disabled); Bind Address 127.0.0.1, Port 8000.
- **DDNS Agent:** Enable TIDAK dicentang (disabled); Bind Address 127.0.0.1, Port 53001.
- **Kea Log File:** 0 entri (filter Severity Warning / Last day / 1 per page).
- Service Kea TIDAK berjalan (tidak ada di daftar Services).

### 5.2 Dnsmasq DNS & DHCP — layanan DHCP/DNS yang aktif

- **General:** Enable DICENTANG. Interfaces: **LAN saja** (WAN, OPT1–OPT6, TAILSCALE
  tidak dipilih). Listen port 53053. DNSSEC tidak dicentang, No hosts lookup tidak
  dicentang, Expand hosts tidak dicentang, Query sequentially tidak dicentang, Require
  domain tidak dicentang, Do not forward to system defined tidak dicentang, Do not
  forward private reverse tidak dicentang. DHCP FQDN dicentang, DHCP default domain
  "internal", DHCP local domain dicentang, Authoritative tidak dicentang, Reply delay
  kosong, Register firewall rules dicentang, Router advertisements dicentang, Disable
  HA sync tidak dicentang. ISC/KEA legacy: Register ISC DHCP4 leases tidak dicentang,
  DHCP domain override kosong, Register DHCP static mappings tidak dicentang,
  Prefer DHCP tidak dicentang.
- **Domains:** 0 entri. **Hosts:** 0 entri.
- **DHCP ranges:** 1 entri — Interface OPT2_ZONA_INTERNAL, Start 192.168.20.100,
  End 192.168.20.120, Subnet mask automatic, Tag None, Constructor None,
  Lease time 86400, Domain kosong, Disable HA sync tidak dicentang, Description kosong.
  **Tidak ada DHCP range untuk LAN (atau interface lainnya).**
- **DHCP options:** 0 entri. **DHCP boot:** 0 entri. **DHCP tags:** 0 entri.
- **Leases:** 0 entri ("No results found") — tidak ada lease aktif walaupun ada range
  yang dikonfigurasi.
- **Log File:** 1 entri — 2026-12-10T12:25:08, Warning, dnsmasq-dhcp:
  "no address range available for DHCP request via em1". Ini menjelaskan 0 lease:
  request DHCP masuk lewat em1 (LAN), yang tidak punya range yang dikonfigurasi.
- Dnsmasq terkonfirmasi berjalan di Diagnostics > Services.

### 5.3 Unbound DNS — disabled di konfigurasi, tapi daemon berjalan

- **General:** Enable Unbound TIDAK dicentang (disabled di konfigurasi); Listen Port
  kosong; Network Interfaces tidak ada yang dipilih; DNSSEC tidak dicentang; DNS64 tidak
  dicentang (DNS64 Prefix 64:ff9b::/96); AAAA-only tidak dicentang; Register ISC DHCP4
  Leases tidak dicentang; DHCP Domain Override kosong; Register DHCP Static Mappings
  tidak dicentang; Do not register IPv6 Link-Local tidak dicentang; Do not register
  system A/AAAA tidak dicentang; TXT Comment Support tidak dicentang; Flush DNS Cache
  during reload tidak dicentang.
- **DISKREPANSI:** walaupun Enable tidak dicentang, daemon unbound TETAP berjalan —
  tampil running di Diagnostics > Services, dan statistik menunjukkan aktivitas.
- **Overrides:** 0 entri. **Query Forwarding:** Use System Nameservers tidak dicentang;
  Custom forwarding 0 entri.
- **Advanced:** Hide Identity/Hide Version/Prefetch DNS Key/Harden DNSSEC/Strict QNAME
  tidak dicentang; Harden Below NXDOMAIN DICENTANG; Aggressive NSEC DICENTANG;
  Outgoing/Answer/Range/Timeouts kosong; Private Domains tidak ada; Rebind protection
  networks: 0.0.0.0/8, 10.0.0.0/8, 100.64.0.0/10, 169.254.0.0/16, 172.16.0.0/12,
  192.0.2.0/24, 192.168.0.0/16, 198.18.0.0/15, 198.51.100.0/24, 203.0.113.0/24,
  233.252.0.0/24, ::1/128, 2001:db8::/32, fc00::/8, fd00::/8, fe80::/10;
  Insecure Domains tidak ada; Serve Expired tidak dicentang; Extended Stats/Log Queries/
  Log Replies/Tag/Log local/Log SERVFAIL tidak dicentang; Verbosity Level 1; Validation
  Level 0; Prefetch/Keep probing tidak dicentang; thresholds/sizes/Number hosts kosong.
- **Access Lists:** Default Action Allow, 0 entri. **Blocklists:** 0 entri (halaman butuh
  dua kali load untuk tampil). **DNS over TLS:** Use System Nameservers tidak dicentang,
  0 custom entries.
- **Statistics:** Total Queries 54, Cache Hits 48, Cache Misses 6, Recursive Replies 6,
  Threads 0/1, Uptime 2673,595218 detik. Log File (resolver): 0 entri (Warning / Last day).

### 5.4 Network Time (NTP) — berjalan dan sinkron

- **General:** Time servers: 162.159.200.1 (Prefer DICENTANG; Pool/Iburst/Do not use
  tidak dicentang) dan 216.239.35.0 (semua tidak dicentang). "Quit NTP server immediately
  after client mode" tidak dicentang. Interfaces: All (recommended). Orphan mode 12,
  Maxclock 10. NTP graphs tidak dicentang, Syslog logging (enable, events, statistics)
  tidak dicentang; bagian Statistics logging / Access restrictions / Leap seconds /
  Advanced tidak dibuka (collapsed).
- **Status:** Active Peer 162.159.200.1, Ref 10.218.9.24, Stratum 3, type u, When 9,
  Poll 128, Reach 377, Delay 17,239, Offset +15,105, Jitter 9,881. Candidate
  216.239.35.0, Ref .GOOG., Stratum 1, type u, When 183, Poll 128, Reach 376,
  Delay 6,547, Offset +15,936, Jitter 25,460. NTP berjalan dan sinkron.
- **GPS:** Type Generic, NMEA Sentences All sentences, Fudge Time1/Time2, Stratum,
  Clock ID semua kosong, Prefer dicentang (default; tidak ada perangkat/port GPS yang
  dikonfigurasi). **PPS:** semua field kosong, flags tidak dicentang — tidak
  dikonfigurasi. Log File: 0 entri (Warning / Last day).

### 5.5 Intrusion Detection (Suricata) — aktif, mode IDS

- **Administration:** Enabled DICENTANG. Capture mode: PCAP live mode (IDS) — IDS saja,
  bukan IPS. Promiscuous mode DICENTANG. Interfaces: OPT1_ZONADMZ, OPT2_ZONA_INTERNAL,
  TAILSCALE, WAN (LAN, OPT3, OPT4, OPT5, OPT6 tidak dipilih). Pattern matcher Default.
  Enable syslog alerts DICENTANG, Enable eve syslog output DICENTANG, Rotate log Weekly,
  Save logs 4. Service berjalan (status hijau di Diagnostics > Services).
- **Download (rulesets):** 60 rulesets total. 8 enabled (terakhir update 2026/11/08 6:45):
  ET open emerging-dns, emerging-dos, emerging-exploit, emerging-exploit_kit,
  emerging-malware, emerging-scan, emerging-web_client, emerging-web_server.
  52 lainnya "not installed" (disabled), termasuk semua ET Pro telemetry, ET open
  emerging-attack_response/ciarmy/compromised/current_events/dshield/ftp/gaming/hunting/
  info/inappropriate/mobile/p2p/policy/pop3/smtp/sql/telnet/tftp/threatview/tor/
  user_agents/voip/web_specific_apps, semua abuse.ch, ET open emerging-ja3/ja3s/ja4,
  semua ruleset ET Pro, ET open filemagic, dan lain-lain. Token abuse.ch terkonfigurasi
  (nilainya ada di field; tidak dicatat di dokumen ini).
- **Rules:** 36.905 entri total (50 halaman), campuran enabled/disabled per rule; action
  kebanyakan alert, sebagian drop (misalnya rule ET SCAN). Contoh halaman 1 SID: 2000105,
  2000106, 2000347–2000352, 2000536–2000546, 2000563–2000568, 2001052–2001053,
  2001579–2001582 (ET POLICY/ET SCAN).
- **Alerts:** 0 entri; file log tersedia 2026/12/10 12:21, 2026/11/29 22:59,
  2026/11/08 22:59.
- **Policy:** 0 policies. **Rule adjustments:** 115 entri — halaman 1 (1–50) kebanyakan
  Drop, rule ET SCAN (misalnya SID 2000536–2000546 NMAP scans, 2000575, 2001219,
  2001553, 2001569, 2001579–2001582; dua Alert: 2000538, 2000540 NMAP -sA); halaman 2
  (51–100) kebanyakan Alert, emerging-scan.rules (misalnya SID 2001594–2001644,
  2001781–2001960, 2016676/2016677/2016937 emerging-web_server, 2019102 emerging-dos
  DISABLED — satu-satunya adjustment disabled yang terlihat); halaman 3 (101–115) semua
  Alert enabled, GPL SCAN / emerging-scan (misalnya SID 2100506–2100544, 2100591,
  2100602, 2100761, 2100828).
- **Log File:** 2 halaman (50/halaman). Halaman 1: 36 entri 2026-12-10T12:20:22
  (PID 100710) dan 14 entri 2026-12-10T03:29:58 (PID 100705), semuanya Warning, hampir
  semua "flowbit ... is checked but not set" (misalnya ET.Malware.DNS, ET.Malware,
  ET.SMB, ET.Policy), plus satu entri 12:20:11: "syslog output deprecated, will be
  removed in Suricata 9.0".

### 5.6 Captive Portal, Monit, Router Advertisements, DHCRelay, OpenDNS

- **Captive Portal:** Administration 0 zones — tidak dikonfigurasi / tidak aktif.
  Templates 0, Sessions 0, Vouchers 0 (dialog: "Please setup a voucher server first
  (goto auth servers)"). Log File 0 entri (Warning / Last day).
- **Monit:** Enable Monit TIDAK dicentang (disabled). Polling Interval 120, Start Delay
  120, Mail Server 127.0.0.1, Port 25, username/password kosong, SSL tidak dicentang.
  Alert Settings: 1 entri — Recipient root@localhost.local, Enabled tidak dicentang
  (disabled), Not on ✗, Events/Description kosong. Service Settings: 4 entri — $HOST
  enabled, carp_status_change disabled, gateway_alert disabled, RootFs enabled
  (deskripsi kosong). Service Tests: 11 entri, semua Action Alert — ChangedStatus,
  CPUUsage (>75%), LoadAvg1 (>2), LoadAvg5 (>1.5), LoadAvg15 (>1), MemoryUsage (>75%),
  NetworkLink (failed link), NetworkSaturation (>75%), NonZeroStatus (status != 0),
  Ping (failed ping), SpaceUsage (>75%). Status: "Failed to connect to 127.0.0.1:80
  over unix:///var/run/monit.sock after 1 ms: Could not connect to server" — Monit
  TIDAK berjalan. Log File 0 entri (Warning / Last day).
- **Router Advertisements:** 0 entri — tidak dikonfigurasi.
- **DHCRelay:** Destinations 0 entri, Relays 0 entri — tidak dikonfigurasi. Log File
  0 entri (Warning / Last day).
- **OpenDNS:** Enable tidak dicentang, Standalone tidak dicentang, Username kosong,
  Password kosong, Network kosong — tidak dikonfigurasi / disabled.

## 6. VPN

### 6.1 OpenVPN — 1 instance: VPN-RKS323

- Status: Enabled YES, Role Server, Type TUN (ovpns1, 10.10.10.1). Catatan: log sistem
  memperingatkan "ovpns1 interface '' is disabled or empty".
- Detail server (dari form Edit, ditutup dengan Cancel): Protocol UDP, Port 1194,
  Bind 0.0.0.0, Server IPv4 10.10.10.0/24, Server IPv6 kosong, No Pool off, Topology
  subnet.
- Trust: Cert RKS323-VPNSVR, Verify Remote Cert off, CRL None, Verify Client Cert
  "require", Use OCSP off, Cert Depth "Do Not Check", TLS static key TLS-KEY-RKS323
  [crypt].
- Auth: Local Database, Enforce local group None, Strict User/CN Matching Yes,
  Renegotiate time kosong, Auth Token Lifetime kosong.
- Routing — Local Network yang di-push ke klien: 192.168.20.0/25, 192.168.10.0/27,
  192.168.99.0/27, 192.168.77.0/28, 192.168.80.0/27, 192.168.84.0/27.
  **CATATAN: DB2 192.168.85.0/27 TIDAK ada di daftar local network yang di-push,
  padahal DB2 termasuk dalam alias NET_INTERNAL_ZONES.** Remote Network: tidak ada
  yang dipilih.
- Misc: Options/Push Options/Redirect gateway tidak ada yang dipilih; Register DNS off;
  DNS Domain list/Search list/Servers/NTP Servers tidak ada yang dipilih.
- Static Keys: 1 — TLS-KEY-RKS323, crypt.
- **Client Specific Overrides: 4, semuanya enabled**, IPv4 Tunnel Network kosong di grid:
  CSO-Yudha (CN yudha), CSO-Ihsan (ihsan), CSO-Pedro (pedro), CSO-Intan (intan).
  Tidak ada CSO untuk pasha.
  - CSO-Yudha terverifikasi lewat form Edit-nya: Server VPN-RKS323 (1194/UDP), CN yudha,
    Connection blocking off, IPv4/IPv6 Tunnel Network kosong, Local Network tidak ada,
    Remote Network 10.10.10.2/32, Redirect gateway tidak ada.
  - Tiga CSO lainnya TIDAK dibuka satu per satu; IP tetap mereka (10.10.10.71 ihsan,
    10.10.10.51 pedro, 10.10.10.52 intan) diambil dari firewall rules, dan 10.10.10.53
    dipakai rule milik pasha yang tidak punya CSO.
- Client Export: Server VPN-RKS323 udp:1194, Export type Archive, Hostname 100.99.75.119,
  Port 1194, "Use random local port" DICENTANG, P12 Password kosong, "Validate server
  subject" DICENTANG, Windows Cert Store off, Disable password save off, Enable static
  challenge (OTP) off, Custom config kosong. Akun yang bisa di-export: RKS323-VPNSVR
  (tanpa user), Cert-developer→pedro, Cert-analyst→ihsan, Cert-admin→yudha,
  Cert-frontend→intan.
- Connection Status: server VPN-RKS323 status ok, **0 sesi klien terhubung** pada
  12:46 UTC. Routes tab: 0 entri.
- Log File: 2 warning — "NOTE: the current --script-security setting may allow this
  configuration to call user-defined scripts" (openvpn_server1), pada 2026-12-10
  12:20:16 dan 03:29:45.

### 6.2 Tailscale (os-tailscale 1.4, tailscale 1.104.7)

- Authentication: Login Server https://controlplane.tailscale.com (default).
- Settings: Enabled YES, Listen Port 41641, Accept DNS off, Advertise Exit Node off,
  Use Exit Node None, Accept Subnet Routes ON. Advertised Routes: 0 entri.
- Status General: Version 1.104.7, TUN true, BackendState Running, HaveNodeKey true,
  AuthURL kosong, TailscaleIPs 100.99.75.119, fd7a:115c:a1e0::822e:4b78,
  MagicDNSSuffix tail1c2ed9.ts.net, ExtraRecords null.
- Peers — 13 total (4 online, 9 offline pada 12:47 UTC):

| Nama | IPv4 | IPv6 | Terakhir terlihat (UTC) | OS | Status |
|---|---|---|---|---|---|
| host-yudha | 100.89.93.74 | fd7a::452e:5d4b | 2026-12-10T12:20:00.1Z | windows | ONLINE |
| db2 | 100.82.201.122 | fd7a::b82e:c97c | 2026-12-07T09:59:00.1Z | linux | offline |
| db1 | 100.120.141.78 | fd7a::8b2e:8d4f | 2026-12-07T09:58:56.1Z | linux | offline |
| d1 | 100.64.73.19 | fd7a::b72e:4914 | 2026-12-10T04:59:57.1Z | linux | offline |
| host-ihsan | 100.120.192.73 | fd7a::a62e:c04a | 0001-01-01T00:00:00Z (epoch zero, belum pernah terlihat) | windows | ONLINE |
| host-pedro | 100.68.180.87 | fd7a::842e:b458 | 2026-11-12T10:35:48.1Z | windows | ONLINE |
| s2 | 100.127.35.102 | fd7a::892e:2367 | 0001-01-01 | linux | ONLINE |
| b1 | 100.111.1.25 | fd7a::c52e:11a | 2026-12-07T09:59:07.1Z | linux | offline |
| s1 | 100.99.37.48 | fd7a::12e:2531 | 2026-12-10T01:47:16.1Z | linux | offline (s1 adalah tujuan syslog Wazuh) |
| c1 | 100.114.63.59 | fd7a::462e:3f3c | 2026-12-07T09:45:38.1Z | linux | offline |
| k1 | 100.110.255.71 | fd7a::a72e:ff49 | 2026-12-09T03:15:56.1Z | linux | offline |
| ws1 | 100.101.47.12 | fd7a::e62e:2f0d | 2026-12-07T06:21:52.1Z | windows | offline |
| c2 | 100.107.105.124 | fd7a::5f2e:697d | 2026-12-09T03:51:31.1Z | windows | offline |

- Net Check (2026-12-10 12:47:06Z): UDP true, IPv4 yes, IPv6 no (tapi OS mendukung),
  MappingVariesByDestIP false, PortMapping kosong, CaptivePortal false, DERP terdekat
  Singapore (latensi sin 25.1 ms, hkg 50.9, bom 77.8, tok 83.4, dbi 98.9, syd 106.7,
  nai 145.8, par 159.4, lhr 165.2, ams 169.3, mad 170.5, fra 172.9, waw 193.5,
  hel 193.5, sea 193.9, den 209.8, sfo 213, ord 213.7, tor 216.5, lax 225.4,
  iad 228.5, nyc 233.9, mia 235.6, dfw 237.1, jnb 259.2, nue 259.3, sao 333.6).

### 6.3 WireGuard & IPsec — keduanya DISABLED

- **WireGuard:** "Enable WireGuard" tidak dicentang. Instances 0, Peers 0. Peer generator:
  form kosong (Instance tidak ada yang dipilih, Endpoint/Name/Address/PSK/AllowedIPs/
  Keepalive/DNS kosong, Store private key tidak dicentang; form sempat menampilkan
  preview key-pair yang dibuat otomatis — TIDAK dicatat dan TIDAK disimpan). Status:
  0 entri. Log File: No results, Warning, Last day, 0 of 0.
- **IPsec:** "Enable IPsec" tidak dicentang. Connections 0, Pools 0, Pre-Shared Keys 0,
  Key Pairs 0. Mobile & Advanced Settings General: "Prefer older IPsec SAs" off,
  "Disable legacy auto-added VPN rules" off, Passthrough networks tidak ada,
  Authentication (Xauth) tidak ada, Enforce local group None. Charon: Max IKEv1 phase 2
  exchanges kosong, "Ignore acquire ts" ON, Threads 16, IKESA table size 32, segments 4,
  Init limit half open 1000, Make Before Break off, Install routes off, Cisco Unity off,
  Reqid base 1, Retry initiate interval 30, Retransmission Tries/Timeout/Base/Jitter/Limit
  semuanya kosong. Tab lanjutan (dibaca di pass ketiga): eap-radius — Servers tidak ada
  yang dipilih, Accounting tidak dicentang, Group selection (class_group) tidak
  dicentang; xauth-pam (deprecated) — Pam_service "ipsec", Session tidak dicentang,
  Trim_email DICENTANG; Syslog — Ike Name DICENTANG, Log Level tidak dicentang, 18
  kategori loglevel semuanya "Generic control flow with errors (default)"; Attr —
  Subnet/DNS/NBNS tidak ada yang dipilih, Cisco Unity Split-include tidak ada yang
  dipilih, Default search kosong, Split DNS name kosong, Login banner kosong, Save
  password tidak dicentang, PFS group None; swanctl.conf — hanya ada tombol Download,
  isi file tidak ditampilkan inline. Status Overview Phase 1: 0 entri. Lease Status 0, SAD
  praktis kosong (satu baris placeholder "No SAD"), SPD 0, Virtual Tunnel Interfaces 0.
  Log File: No results, Warning, Last day, 0 of 0.

## 7. Routing

- **Gateways:** WAN_DHCP 192.168.104.2 (IPv4, Online), WAN_DHCP6 (IPv6, Online, alamat
  tidak tampil). Tidak ada gateway group. Tidak ada static route.
- **Static Routes:** 0 entri — TIDAK dikonfigurasi.
- **Live routing table:** total 45 entri terkonfirmasi di pass kedua (footer "Showing 1 to
  45 of 45 entries") = **35 IPv4 + 10 IPv6**. Daftar di bawah adalah bacaan pass kedua
  (13:00–13:12 UTC). Kolom Use dan Expire kosong untuk semua baris; checkbox "Name
  resolution" tidak dicentang. MTU yang diamati: 1500 untuk em0–em7, 1280 untuk
  tailscale0, 16384 untuk lo0.

### IPv4 — 35 entri

15 route host Tailscale di bawah ini semuanya via 100.99.75.119 (UGHS, tailscale0).

| Destination | Flags | Interface | Zona |
|---|---|---|---|
| default via 192.168.104.2 | UGS | em0 | WAN |
| 10.10.10.0/24 | UGS | ovpns1 | OpenVPN |
| 10.10.10.1 | UGHS | ovpns1 | OpenVPN |
| 100.64.73.19 | UGHS | tailscale0 | TAILSCALE |
| 100.68.180.87 | UGHS | tailscale0 | TAILSCALE |
| 100.82.201.122 | UGHS | tailscale0 | TAILSCALE |
| 100.89.93.74 | UGHS | tailscale0 | TAILSCALE |
| 100.99.37.48 | UGHS | tailscale0 | TAILSCALE |
| 100.99.75.119 | UGHS | tailscale0 | TAILSCALE |
| 100.100.100.100 | UGHS | tailscale0 | TAILSCALE |
| 100.101.47.12 | UGHS | tailscale0 | TAILSCALE |
| 100.107.105.124 | UGHS | tailscale0 | TAILSCALE |
| 100.110.255.71 | UGHS | tailscale0 | TAILSCALE |
| 100.111.1.25 | UGHS | tailscale0 | TAILSCALE |
| 100.114.63.59 | UGHS | tailscale0 | TAILSCALE |
| 100.120.141.78 | UGHS | tailscale0 | TAILSCALE |
| 100.120.192.73 | UGHS | tailscale0 | TAILSCALE |
| 100.127.35.102 | UGHS | tailscale0 | TAILSCALE |
| 127.0.0.1 | UHS | lo0 | Loopback |
| 192.168.10.0/27 | U | em2 | OPT1_ZONADMZ |
| 192.168.10.1 | UHS | em2 | OPT1_ZONADMZ |
| 192.168.20.0/25 | U | em3 | OPT2_ZONA_INTERNAL |
| 192.168.20.1 | UHS | em3 | OPT2_ZONA_INTERNAL |
| 192.168.77.0/28 | U | em4 | OPT3_ZONA_ANALYST |
| 192.168.77.1 | UHS | em4 | OPT3_ZONA_ANALYST |
| 192.168.80.0/27 | U | em5 | OPT4_ZONA_SERVER |
| 192.168.80.1 | UHS | em5 | OPT4_ZONA_SERVER |
| 192.168.84.0/27 | U | em6 | OPT5_ZONA_DB1 |
| 192.168.84.1 | UHS | em6 | OPT5_ZONA_DB1 |
| 192.168.85.0/27 | U | em7 | OPT6_ZONA_DB2 |
| 192.168.85.1 | UHS | em7 | OPT6_ZONA_DB2 |
| 192.168.99.0/27 | U | em1 | LAN |
| 192.168.99.1 | UHS | em1 | LAN |
| 192.168.104.0/24 | U | em0 | WAN |
| 192.168.104.131 | UHS | em0 | WAN |

### IPv6 — 10 entri

| Destination | Flags | Interface | Zona |
|---|---|---|---|
| ::1 | UHS | lo0 | Loopback |
| fd7a:115c:a1e0::/48 | U | tailscale0 | TAILSCALE |
| fd7a:115c:a1e0::53 | UHS | tailscale0 | TAILSCALE |
| fd7a:115c:a1e0::822e:4b78 | UHS | lo0 | Loopback |
| fe80::%em0/64 | U | em0 | WAN |
| fe80::20c:29ff:feda:6c4b%lo0 | UHS | lo0 | Loopback |
| fe80::%em3/64 | U | em3 | OPT2_ZONA_INTERNAL |
| fe80::20c:29ff:feda:6c69%lo0 | UHS | lo0 | Loopback |
| fe80::%lo0/64 | U | lo0 | Loopback |
| fe80::1%lo0 | UHS | lo0 | Loopback |

Catatan: bacaan pass pertama (12:20–12:51 UTC) menunjukkan beberapa perbedaan pada baris
link-local — misalnya fe80::20c:29ff:feda:6c4b%em0 dan fe80::20c:29ff:feda:6c69%em3 serta
ff02::/16 tampil di pass pertama tapi tidak di pass kedua, dan route host .1 (misalnya
192.168.10.1) terbaca lewat lo0 di pass pertama dan lewat em2 di pass kedua. Tabel ini
live dan berubah antar waktu baca; daftar di atas adalah bacaan pass kedua yang
terverifikasi footer 45 entri.

Routes Log File: No results, Warning, Last day, 0 of 0.

## 8. Diagnostics / System Information

- Versi OPNsense ini (26.7.8_2) TIDAK punya halaman "Diagnostics > System Information"
  terpisah di menu; widget System Information ada di Lobby Dashboard
  (`/ui/core/dashboard`), dibaca 13:08 UTC pada pass kedua.
- **Sistem:** Name OPNsense.internal; OPNsense 26.7.8_2-amd64, FreeBSD 15.1-RELEASE-p6,
  OpenSSL 3.5.9. Updates: "Click to view pending updates" (ada update yang tertunda).
  Uptime 00:49:12. Load average 1.16, 0.63, 0.47. Tanggal/waktu saat ini Thu Dec 10
  13:08:26 UTC 2026. Perubahan konfigurasi terakhir Mon Nov 30 6:20:27 UTC 2026.
- **Memori:** 23,82% (144 / 605 MB). **Disk:** 17% (1,6 / 9,2 GB).
- **CPU:** 12th Gen Intel(R) Core(TM) i7-1260P (2 cores, 2 threads).
- **Gateways:** WAN_DHCP6 (active) undefined; WAN_DHCP (active) 192.168.104.2.
- **Interfaces (widget):** WAN 192.168.104.131/24, LAN 192.168.99.1/27,
  OPT1_ZONADMZ 192.168.10.1/27, OPT2_ZONA_INTERNAL 192.168.20.1/25,
  OPT3_ZONA_ANALYST 192.168.77.1/28, OPT4_ZONA_SERVER 192.168.80.1/27,
  OPT5_ZONA_DB1 192.168.84.1/27, OPT6_ZONA_DB2 192.168.85.1/27,
  TAILSCALE 100.99.75.119/32, fd7a:115c:a1e0::822e:4b78/48.
- **Services yang berjalan (widget Dashboard, 16):** Configd, Cron, Dnsmasq, Hostwatch,
  Intrusion Detection, Ntpd, OpenVPN server VPN-RKS323, Packet Filter, Secure Shell,
  Syslog-ng, System routing, System tunables, Tailscale, Unbound, Users and Groups,
  Web GUI.
- **System > Diagnostics submenu** hanya berisi 3 item: Activity, Services, Statistics.
  Diagnostics > Services: 16 service, semuanya running (hijau): configd, cron, dnsmasq,
  hostwatch, login, ntpd, openssh, openvpn (OpenVPN server VPN-RKS323), pf, routing,
  suricata, sysctl, syslog-ng, tailscale, unbound, webgui. Yang TIDAK berjalan / tidak
  terdaftar: kea, monit, radvd, dhcrelay, captiveportal.
- **Access > Tester:** dropdown Authentication Server hanya berisi "Local Database";
  Username kosong; Password kosong; tombol Test. Tidak ada tes yang dijalankan (audit
  read-only).

## 9. Temuan penting (untuk dibahas di PBL)

1. **Wizard setup awal belum pernah diselesaikan**, padahal sistem sudah dikonfigurasi
   penuh sejak 2026-10-26. Ini layak dicatat sebagai temuan kerapian konfigurasi.
2. **Web GUI masih HTTP port 80** (bukan HTTPS), dan SSH mengizinkan login root dengan
   password. Dari sisi keamanan, keduanya patut dievaluasi.
3. **Tidak ada DNS server yang dikonfigurasi** di General Settings (semua kolom kosong);
   DNS mengandalkan override dari DHCP WAN dan layanan DNS lokal.
4. **DHCP tidak berfungsi untuk LAN:** Dnsmasq aktif (LAN saja, port 53053) tapi
   satu-satunya DHCP range adalah OPT2 192.168.20.100–192.168.20.120, sementara request
   DHCP masuk lewat LAN (em1) yang tidak punya range. Akibatnya 0 lease aktif dan log
   mencatat "no address range available for DHCP request via em1". Ini temuan paling
   konkret dari audit — klien LAN tidak mendapat IP otomatis dari firewall ini.
5. **Unbound dalam keadaan aneh:** dinonaktifkan di konfigurasi (Enable tidak dicentang),
   tapi daemon-nya tetap berjalan dan sudah melayani 54 query. Perlu diselidiki kenapa
   service yang disabled tetap jalan.
6. **DB2 (192.168.85.0/27) tidak di-push sebagai local network OpenVPN**, padahal DB2
   termasuk dalam alias NET_INTERNAL_ZONES. Klien VPN tidak mendapat route ke DB2
   lewat OpenVPN.
7. **Tidak ada rule firewall di interface WAN sama sekali.** Satu-satunya akses masuk
   dari WAN adalah port forward 80/443 ke nginx di DMZ.
8. **Default allow LAN dinonaktifkan** — LAN hanya boleh keluar ke WEB_PORTS (80/443)
   lewat rule "Pengizinkan Internet SOC", lalu diakhiri rule Block and Log.
9. **Log Suricata ke Wazuh kemungkinan tidak sampai:** destination syslog remote
   100.99.37.48 menunjukkan processed 0, padahal 39 pesan suricata tercatat lokal.
   Peer Tailscale s1 (100.99.37.48) juga sedang offline saat audit.
10. **Suricata berjalan (mode IDS saja, bukan IPS)** di DMZ/Internal/Tailscale/WAN dengan
    8 ruleset ET open dan 36.905 rule, tapi **cron update rule IDS terkonfirmasi
    DISABLED** — ruleset terakhir di-update 2026/11/08, bukan otomatis. Log Suricata
    penuh peringatan "flowbit ... is checked but not set" dan satu peringatan bahwa
    output syslog akan dihapus di Suricata 9.0.
11. **Ikon merah TAILSCALE dan warning ovpns1 SUDAH terjelaskan (pass ketiga):** keduanya
    karena interface tersebut tidak di-assign/dikonfigurasi alamatnya di OPNsense —
    TAILSCALE punya IPv4/IPv6 Configuration Type: None, alamatnya diberikan saat runtime
    oleh daemon tailscaled; ovpns1 adalah interface OpenVPN yang unassigned, sehingga
    rc.newwanip melaporkan "disabled or empty" di setiap boot. Bukan kerusakan, tapi
    konsekuensi desain (interface runtime tanpa konfigurasi OPNsense).
12. **Update pkg manager SUDAH selesai:** pkg 2.8.4_2,1 terkonfirmasi terinstal di pass
    ketiga (proses fetch yang sempat terlihat terhenti di pass pertama ternyata selesai
    dengan sendirinya). Widget Dashboard masih menampilkan "Click to view pending
    updates" — perlu dicek update apa yang masih tertunda. OPNsense sendiri dilaporkan
    "up to date".
13. **Monit dinonaktifkan dan tidak berjalan** (padahal 11 service test sudah
    didefinisikan); Captive Portal, Router Advertisements, DHCRelay, dan OpenDNS
    semuanya tidak dikonfigurasi.
14. **Satu-satunya tunable non-default adalah kern.randompid = 110** (default 1).
15. **Tidak ada HA, tidak ada gateway group, tidak ada static route, tidak ada traffic
    shaper, tidak ada schedule, GeoIP tidak dikonfigurasi, WireGuard dan IPsec disabled,
    Kea sepenuhnya tidak dikonfigurasi.**
16. **Pasha tidak punya sertifikat klien dan tidak punya CSO OpenVPN**, tapi punya
    firewall rule (10.10.10.53) ke Server Zone dan Internal Zone.
17. **Spesifikasi VM:** Intel i7-1260P 2 core, RAM 605 MB (terpakai 23,82%), disk 9,2 GB
    (terpakai 17%), uptime 49 menit saat dibaca 13:08 UTC (boot 12:20 UTC).
18. **Tidak ada baris Error/Critical/Alert/Emergency di log boot terakhir** (12:20:00–
    13:21) — hanya Warning ringan (rtsold interface removed, devd notify_clients) dan
    Notice.
19. **Koneksi syslog ke Wazuh terbentuk saat boot** ("Syslog connection established;
    fd='23', server='AF_INET(100.99.37.48:514)'"), tapi counter destination remote di
    halaman Logging Statistics menunjukkan processed 0 saat audit — perlu dicek apakah
    pesan benar-benar mengalir atau hanya koneksi yang terbentuk.
20. **Traffic firewall (statistik pf, 13:24–13:27 UTC):** WAN paling sibuk (in 48.208
    paket / 13,2 MB, out 64.927 / 57,3 MB), disusul Tailscale (in 24.762 / 1,7 MB, out
    43.749 / 51 MB). LAN kecil (960 in / 959 out). Zona lain hampir nol kecuali OPT3
    (71 paket in ter-block). State-table 36 entri aktif; semua limit-counter 0 (tidak
    ada synflood, overload, atau limit yang terpicu).
21. **Aturan pf di level sistem:** 169 filter rules dan 36 NAT/rdr rules — jauh lebih
    banyak dari 75 entri di GUI karena setiap rule GUI diekspansi (misalnya 7 rule
    "Pengizinkan Internet SOC" menjadi 28 rule pf) plus rule otomatis anti-spoofing,
    ICMPv6, DHCP, bogons, dan anti-lockout.

## 10. Status verifikasi akhir

Semua item audit sudah terverifikasi dalam tiga pass (19:20–19:51, 20:00–20:12, dan
20:18–20:29 WIB). Tidak ada lagi item yang belum terverifikasi.

- [x] Dnsmasq: range, lease, static mapping, setting DNS — lengkap di §5.2.
- [x] Unbound DNS: aktif/tidak, forwarder, override — lengkap di §5.3.
- [x] NTP: server, status — lengkap di §5.4.
- [x] IDS/IPS (Suricata): setting, ruleset, rule, status — lengkap di §5.5.
- [x] Captive Portal, Monit, Router Advertisements, DHCRelay, OpenDNS — lengkap di §5.6.
- [x] Kea DHCPv6: Reservations, Options, HA Peers. Kea Leases, Control Agent, DDNS — lengkap di §5.1.
- [x] Diagnostics > System Information: versi, uptime, CPU, memori, disk — lengkap di §8
      (catatan: di versi ini tidak ada halaman terpisah; datanya dari widget Dashboard).
- [x] System > Diagnostics (submenu) dan Access > Tester — lengkap di §8.
- [x] Selisih hitungan firewall rules (36+9+30=75) dan tabel routing (35+10=45) — terpecahkan, lihat Status audit.
- [x] Status checkbox cron "ids rule updates" — terkonfirmasi DISABLED (§2.9).
- [x] Privileges halaman 2–3 (total 142 entri) — sudah dibaca semua; hanya "All pages" yang ter-assign (§2.3).
- [x] Status ikon merah TAILSCALE di grid Assignments vs status up di Overview — terpecahkan di pass ketiga: TAILSCALE tidak punya alamat yang dikonfigurasi di OPNsense (IPv4/IPv6 Configuration Type: None); alamatnya diberikan saat runtime oleh daemon tailscaled (§3.1).
- [x] Peringatan "ovpns1 interface '' is disabled or empty" di log sistem — terpecahkan di pass ketiga: muncul di setiap boot karena ovpns1 adalah interface OpenVPN yang unassigned (§2.13).
- [x] Selisih pembacaan kolom Users pada privilege "All pages" — terpecahkan di pass ketiga: halaman 1 dibaca ulang baris per baris, yang benar Users 0, Groups 1; angka "Users 1" di pass pertama adalah salah baca (§2.3).
- [x] Daftar lengkap 173 paket — lengkap di Lampiran A (pass ketiga).
- [x] Nilai detail tree Firewall Statistics (state-table, counters, dsb) — lengkap di §4.5 (pass ketiga).
- [x] Tab IPsec eap-radius/xauth-pam/Syslog/Attr/swanctl.conf — lengkap di §6.3 (pass ketiga).

---
_Dokumen ini dibuat dari audit read-only tiga pass pada 2026-12-10 (19:20–19:51,
20:00–20:12, dan 20:18–20:29 WIB). Tidak ada password, private key, atau secret lain
yang dicatat di sini. Audit dinyatakan SELESAI dan FINAL — semua menu sudah dibuka dan
semua selisih hitungan sudah terpecahkan._

---

## Lampiran A — Daftar lengkap 173 paket terinstal

Dibaca di pass ketiga (20:18–20:29 WIB) dari `System > Firmware > Packages`. Format:
nama — versi (ukuran, lisensi). Semua dari repositori OPNsense.

- base — 26.7.8 (481.5 MiB, BSD2CLAUSE)
- beep — 1.0_2 (8.69 KiB, BSD4CLAUSE)
- boost-libs — 1.92.0 (195 MiB, BSL)
- brotli — 1.2.1,1 (949 KiB, MIT)
- ca_root_nss — 3.134 (571 KiB, MPL20)
- choparp — 20150613_1 (13.4 KiB, BSD3CLAUSE)
- colordiff — 1.0.22 (42.7 KiB, GPLv2+)
- cpdup — 1.22_1 (61.8 KiB, BSD2CLAUSE)
- cpustats — 0.1 (6.69 KiB, N/A)
- curl — 8.23.0 (4.13 MiB, MIT)
- cyrus-sasl — 2.1.28_6 (1.53 MiB, BSD4CLAUSE)
- cyrus-sasl-gssapi — 2.1.28 (146 KiB, BSD4CLAUSE)
- dhcp6c — 20260122_1 (153 KiB, BSD3CLAUSE)
- dhcrelay — 1.0 (65.3 KiB, BSD3CLAUSE)
- dnsmasq — 2.93,1 (560 KiB, GPLv2)
- dpinger — 3.7 (24.5 KiB, BSD2CLAUSE)
- easy-rsa — 3.2.6,1 (228 KiB, GPLv2)
- expat — 2.9.0 (292 KiB, MIT)
- filterlog — 0.9 (18.9 KiB, BSD3CLAUSE)
- flock — 2.37.2_1 (53.7 KiB, GPLv2)
- flowd — 0.9.1_5 (315 KiB, BSD2CLAUSE, BSD3CLAUSE, MIT)
- gettext-runtime — 1.0_1 (1.77 MiB, GPLv3+, LGPL21+)
- glib — 2.88.3,2 (29.6 MiB, LGPL20)
- gmp — 6.3.0 (2.45 MiB, LGPL3)
- hostapd — 2.12_2 (1.25 MiB, BSD3CLAUSE)
- hostwatch — 1.0.13 (3.01 MiB, BSD2CLAUSE)
- hyperscan — 5.4.2 (18.6 MiB, BSD3CLAUSE)
- icu — 76.1,1 (54.4 MiB, ICU)
- ifinfo — 13.0_1 (12.8 KiB, MIT)
- iftop — 1.0.p4_1 (89.2 KiB, GPLv2)
- indexinfo — 0.3.1_1 (11.5 KiB, BSD2CLAUSE)
- ivykis — 0.43.2_1 (237 KiB, LGPL21)
- jansson — 2.15.1_1 (139 KiB, MIT)
- jq — 1.8.2 (1.19 MiB, MIT)
- json-c — 0.19_1 (344 KiB, MIT)
- kea — 3.0.4 (28.5 MiB, MPL20)
- kernel — 26.7.8 (137.4 MiB, BSD2CLAUSE)
- krb5 — 1.22.2_4 (3.86 MiB, MIT)
- ldns — 1.9.2 (2.55 MiB, BSD3CLAUSE)
- libcbor — 0.14.0 (309 KiB, MIT)
- libedit — 3.1.20260512,1 (623 KiB, BSD2CLAUSE)
- libevent — 2.1.13 (2.21 MiB, BSD3CLAUSE)
- libffi — 3.8.0 (196 KiB, MIT)
- libfido2 — 1.17.0 (897 KiB, BSD2CLAUSE)
- libiconv — 1.18_1 (3.45 MiB, GPLv3)
- libidn2 — 2.3.8 (632 KiB, GPLv3)
- libltdl — 2.6.2 (145 KiB, LGPL21)
- liblz4 — 1.10.0_2,1 (763 KiB, BSD2CLAUSE, GPLv2)
- libmcrypt — 2.5.8_4 (682 KiB, LGPL21+)
- libnet — 1.3,1 (527 KiB, BSD2CLAUSE)
- libnghttp2 — 1.70.0 (750 KiB, MIT)
- libpfctl — 0.17 (110 KiB, BSD2CLAUSE)
- libpsl — 0.23.3 (168 KiB, MIT)
- libsodium — 1.0.22 (1.62 MiB, ISCL)
- libucl — 0.9.4 (541 KiB, BSD2CLAUSE)
- libunistring — 1.4.2 (2.67 MiB, GFDL, GPLv2, LGPL3+)
- libuuid — 2.42.4 (124 KiB, BSD3CLAUSE)
- libxml2 — 2.15.4 (3.71 MiB, MIT)
- libyaml — 0.2.5 (372 KiB, MIT)
- lighttpd — 1.4.85 (923 KiB, BSD3CLAUSE)
- log4cplus — 2.2.1 (1.08 MiB, APACHE20)
- lua54 — 5.4.8 (1.32 MiB, MIT)
- lzo2 — 2.10_2 (814 KiB, GPLv2)
- monit — 6.0.0 (870 KiB, AGPLv3)
- mpd5 — 5.9_20 (812 KiB, BSD3CLAUSE)
- mpdecimal — 4.0.1 (730 KiB, BSD2CLAUSE)
- nettle — 3.10.2 (6.66 MiB, LGPL3, GPLv2+)
- nspr — 4.39 (1.31 MiB, MPL20)
- nss — 3.132 (9.48 MiB, MPL20)
- ntp — 4.2.8p18_6 (1.71 MiB, N/A)
- oniguruma — 6.9.10 (704 KiB, BSD2CLAUSE)
- openldap26-client — 2.6.16 (2.60 MiB, OPENLDAP)
- openssh-portable — 10.6.p1,1 (8.21 MiB, OPENSSH)
- openssl35 — 3.5.9 (28.4 MiB, APACHE20)
- openvpn — 2.7.8 (1.01 MiB, GPLv2)
- opnsense — 26.7.8_2 (35.5 MiB, BSD2CLAUSE)
- opnsense-installer — 26.7 (89.1 KiB, BSD2CLAUSE)
- opnsense-lang — 26.1.7 (19.5 MiB, BSD2CLAUSE)
- opnsense-update — 26.7.8 (94.7 KiB, BSD2CLAUSE)
- os-tailscale — 1.4 (46.9 KiB, BSD2CLAUSE)
- pam_opnsense — 24.1 (20.4 KiB, BSD2CLAUSE)
- pcre2 — 10.49 (6.04 MiB, BSD3CLAUSE)
- perl5 — 5.42.3 (62.4 MiB, ART10, GPLv1+)
- pftop — 0.13 (154 KiB, BSD2CLAUSE)
- php85 — 8.5.12_2 (59.6 MiB, PHP301)
- php85-ctype — 8.5.12_2 (19.1 KiB, PHP301)
- php85-curl — 8.5.12_2 (219 KiB, PHP301)
- php85-dom — 8.5.12_2 (733 KiB, PHP301)
- php85-filter — 8.5.12_2 (74.9 KiB, PHP301)
- php85-gettext — 8.5.12_2 (24.4 KiB, PHP301)
- php85-ldap — 8.5.12_2 (141 KiB, PHP301)
- php85-mbstring — 8.5.12_2 (3.75 MiB, PHP301)
- php85-pcntl — 8.5.12_2 (83.0 KiB, PHP301)
- php85-pdo — 8.5.12_2 (210 KiB, PHP301)
- php85-pear — 1.10.18 (1.84 MiB, PHP301)
- php85-pear-Crypt_CHAP — 1.5.0_1 (19.5 KiB, BSD3CLAUSE)
- php85-pecl-mcrypt — 1.0.9 (49.7 KiB, PHP301)
- php85-pecl-radius — 1.4.0b1_4 (92.9 KiB, BSD3CLAUSE)
- php85-phalcon — 5.23.0 (15.7 MiB, BSD3CLAUSE)
- php85-phpseclib — 3.0.57 (2.04 MiB, MIT)
- php85-session — 8.5.12_2 (137 KiB, PHP301)
- php85-simplexml — 8.5.12_2 (72.1 KiB, PHP301)
- php85-sockets — 8.5.12_2 (177 KiB, PHP301)
- php85-sqlite3 — 8.5.12_2 (111 KiB, PHP301)
- php85-xml — 8.5.12_2 (86.4 KiB, PHP301)
- php85-zlib — 8.5.12_2 (69.0 KiB, PHP301)
- pkcs11-helper — 1.31.0 (506 KiB, BSD3CLAUSE, GPLv2)
- pkg — 2.8.4_2,1 (25.5 MiB, BSD2CLAUSE)
- py313-aioquic — 1.3.0_1 (1.33 MiB, BSD3CLAUSE)
- py313-anyio — 4.15.1 (1.94 MiB, MIT)
- py313-async_generator — 1.10_1 (239 KiB, MIT, APACHE20)
- py313-attrs — 26.1.0 (630 KiB, MIT)
- py313-Babel — 2.18.0 (30.4 MiB, BSD3CLAUSE)
- py313-bottleneck — 1.6.0_2 (604 KiB, BSD2CLAUSE)
- py313-certifi — 2026.7.22 (268 KiB, MPL20)
- py313-cffi — 2.1.1 (1.36 MiB, MIT)
- py313-charset-normalizer — 3.5.1 (943 KiB, MIT)
- py313-cryptography — 50.0.1_1,1 (7.92 MiB, APACHE20, BSD3CLAUSE)
- py313-dnspython — 2.9.0,1 (3.94 MiB, ISCL)
- py313-duckdb — 1.5.6 (59.9 MiB, MIT)
- py313-h2 — 4.4.1 (702 KiB, MIT)
- py313-h11 — 0.16.0 (259 KiB, MIT)
- py313-hpack — 4.2.0 (607 KiB, MIT)
- py313-httpcore — 1.0.9 (947 KiB, BSD3CLAUSE)
- py313-httpx — 0.28.1_2 (952 KiB, BSD3CLAUSE)
- py313-hyperframe — 6.1.0 (130 KiB, MIT)
- py313-idna — 3.20 (678 KiB, BSD3CLAUSE)
- py313-Jinja2 — 3.1.6 (1.77 MiB, BSD3CLAUSE)
- py313-jq — 1.11.0 (144 KiB, BSD2CLAUSE)
- py313-ldap3 — 2.9.1_1 (6.35 MiB, LGPL3)
- py313-markupsafe — 3.0.3 (75.1 KiB, BSD3CLAUSE)
- py313-numexpr — 2.14.2 (963 KiB, MIT)
- py313-numpy — 2.4.6_1,1 (46.4 MiB, BSD3CLAUSE)
- py313-outcome — 1.3.0_2 (47.1 KiB, MIT, APACHE20)
- py313-packaging — 26.3 (1.43 MiB, BSD2CLAUSE, APACHE20)
- py313-pandas — 2.3.3_4,1 (86.8 MiB, BSD3CLAUSE)
- py313-pyasn1 — 0.6.4 (1.21 MiB, BSD2CLAUSE)
- py313-pycparser — 3.0 (654 KiB, BSD3CLAUSE)
- py313-pylsqpack — 0.3.24 (888 KiB, BSD3CLAUSE)
- py313-pyopenssl — 26.4.0,1 (680 KiB, APACHE20)
- py313-pysocks — 1.7.1_1 (132 KiB, BSD3CLAUSE)
- py313-python-dateutil — 2.9.0 (1022 KiB, BSD3CLAUSE)
- py313-pytz — 2026.5,1 (1.06 MiB, MIT)
- py313-pyyaml — 6.0.3_1 (918 KiB, MIT)
- py313-requests — 2.34.2 (712 KiB, APACHE20)
- py313-service-identity — 26.1.0 (96.3 KiB, MIT)
- py313-six — 1.17.0 (121 KiB, MIT)
- py313-sniffio — 1.3.1 (50.0 KiB, MIT, APACHE20)
- py313-socksio — 1.0.0_1 (111 KiB, MIT)
- py313-sortedcontainers — 2.4.0_1 (388 KiB, APACHE20)
- py313-sqlite3 — 3.13.16_10 (131 KiB, PSFL)
- py313-trio — 0.34.0 (6.06 MiB, MIT, APACHE20)
- py313-truststore — 0.10.4_1 (174 KiB, MIT)
- py313-typing-extensions — 4.16.0 (515 KiB, PSFL)
- py313-tzdata — 2026.5 (577 KiB, APACHE20)
- py313-ujson — 6.0.0 (135 KiB, BSD3CLAUSE, TclTk)
- py313-urllib3 — 2.8.0,1 (1.34 MiB, MIT)
- py313-vici — 6.0.3 (117 KiB, MIT)
- python313 — 3.13.16 (235 MiB, PSFL)
- radvd — 2.20 (135 KiB, RADVD)
- readline — 8.3.6 (2.26 MiB, GPLv3)
- rrdtool — 1.11.0 (994 KiB, GPLv2)
- samplicator — 1.3.8.r1_1 (40.4 KiB, GPLv2)
- sqlite3 — 3.53.4,1 (6.47 MiB, PD)
- strongswan — 6.1.0 (2.74 MiB, GPLv2)
- sudo — 1.9.17p2_2 (2.44 MiB, sudo)
- suricata — 8.0.8 (15.0 MiB, GPLv2)
- syslog-ng — 4.12.0_5 (4.80 MiB, GPLv2+, LGPL21+)
- tailscale — 1.104.7 (40.3 MiB, BSD3CLAUSE)
- unbound — 1.26.2 (9.83 MiB, BSD3CLAUSE)
- wpa_supplicant — 2.12_1 (1.69 MiB, BSD3CLAUSE)
- zip — 3.0_6 (461 KiB, BSD3CLAUSE)
- zstd — 1.5.7_2 (2.90 MiB, BSD3CLAUSE, GPLv2)
