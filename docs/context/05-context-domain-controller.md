# Konteks Domain Controller SOC Lab

Dokumen ini mencatat kondisi Domain Controller dari konteks yang diberikan Yudha pada 11 Desember 2026. Isi belum diverifikasi langsung ke VM.

SOC Lab berjalan di lima laptop: Pasha, Ihsan, Yudha, Pedro, dan Intan. OPNsense menjadi router pusat dan Tailscale menghubungkan laptop. Fase development memakai full mesh Tailscale. Rencana finisher memakai hub-and-spoke, dengan routing utama lewat OPNsense.

## Domain Controller

| Item | Nilai |
|---|---|
| Host fisik | Laptop Pasha, VMware |
| Hostname | `WS1-DC` |
| Domain | `ws1.local` |
| NetBIOS | `WS1` |
| Role | Active Directory Domain Services dan DNS Server |
| Tailscale VM | `100.101.47.12` |

Akun yang dicatat hanya username dan role:

| Role | Username |
|---|---|
| Domain Administrator | `WS1\Administrator` atau `Administrator@ws1.local` |
| Local Administrator / DSRM | `.\Administrator` |

Password disimpan tim di luar repo dan wajib rotasi sebelum presentasi final. Password yang sudah muncul di chat dianggap exposed untuk lab.

## Jaringan DC

| Adapter | Konfigurasi |
|---|---|
| Host-only / domain | `192.168.80.10/27`, gateway `192.168.80.1`, DNS `127.0.0.1`, metric 10 |
| NAT / internet | DHCP VMware, contoh IP `192.168.104.128`, contoh gateway `192.168.104.2`, DNS `127.0.0.1`, metric 50 |

Register alamat adapter NAT ke DNS dimatikan. DNS forwarders memakai `8.8.8.8`, `1.1.1.1`, dan gateway NAT VMware.

## Topologi terkait

| Host | Jaringan atau alamat |
|---|---|
| Ihsan, OPNsense | DMZ `192.168.10.0/27`, Internal `192.168.20.0/25`, Analyst `192.168.77.0/28`, gateway utama `192.168.80.1` |
| Pasha, server dan DC | `192.168.80.0/27` |
| Yudha, Wazuh dan SOC 1 | `192.168.99.0/27`, Tailscale `100.99.37.48` |
| Pedro, database | DB primary `192.168.84.0/27`, DB backup `192.168.85.0/27`, Tailscale disebut `100.98.40.104` |
| Intan, DMZ dan client | Nginx `192.168.10.10/27`, Linux client `192.168.20.11/25` |

IP Tailscale Pedro perlu dicek. Konteks ini menyebut `100.98.40.104`, sedangkan `01-context-umum.md` mencatat Bastion `100.111.1.25`, DB primary `100.120.141.78`, dan DB backup `100.82.201.122`. Belum jelas VM mana yang memakai `100.98.40.104`.

## Riwayat dan risiko terbuka

- AD pernah corrupt setelah rename. Domain Controller di-force removal, folder NTDS dan SYSVOL dibersihkan, lalu server dipromosikan ulang dari nol.
- `utilman.exe` pernah dipakai untuk reset password. Risiko keamanan masih terbuka sampai file asli terverifikasi sudah dikembalikan.
- Ping dari DC ke `192.168.99.10` dan `192.168.84.10` berhasil lewat Tailscale.
- Persistent routes sudah dibersihkan dan tidak ada konflik routing statis yang dicatat.

## Langkah berikutnya

1. Join Windows client ke `ws1.local` dengan DNS `192.168.80.10`.
2. Join Ubuntu client memakai `realmd`, `sssd`, dan `adcli`.
3. Sinkronkan waktu Windows Server, client, dan OPNsense. Selisih harus kurang dari 5 menit agar Kerberos tidak error.
4. Migrasi hub-and-spoke: matikan Tailscale di VM client dan server, arahkan default gateway ke OPNsense `192.168.80.1`, advertise semua route lab dari OPNsense, lalu atur firewall rules.
