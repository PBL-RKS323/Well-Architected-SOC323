# Zona Subnet SOC 323

Lab ini memakai zona subnet, bukan VLAN. Tidak ada switch, trunk, atau tag 802.1Q. Tiap zona adalah subnet sendiri di OPNsense. OPNsense merutekan dan menyaring trafik antar-zona. Tanpa OPNsense, trafik antar-zona tidak jalan. Alamat Tailscale adalah jalur VPN terpisah.

Nama zona: kode urut, lalu fungsi.

## Nama resmi

| Zona | Isi | Subnet | Gateway |
|---|---|---|---|
| Z01-DMZ | Web server, honeypot | 192.168.10.0/27 | 192.168.10.1 |
| Z02-Client | Windows client, Ubuntu client | 192.168.20.0/25 | 192.168.20.1 |
| Z03-SOC | Wazuh, Shuffle | 192.168.30.0/26 | 192.168.30.1 |
| Z04-Analyst | MISP, TheHive | 192.168.40.0/28 | 192.168.40.1 |
| Z05-DC | Domain controller, DNS | 192.168.50.0/27 | 192.168.50.1 |
| Z06-DB-Primary | Database primary | 192.168.60.0/28 | 192.168.60.1 |
| Z07-DB-Backup | Database backup | 192.168.70.0/28 | 192.168.70.1 |

## Pemakaian

- Virtual Network Editor: nama VMnet sama dengan nama zona. Ganti label saja, subnet dan gateway tetap.
- OPNsense: deskripsi interface sama dengan nama zona.
- Laporan: tulis "zona subnet", bukan "VLAN".
- KeePass: satu entri per zona. Isi subnet, gateway, interface, VM, dan host. Password dan token hanya di KeePass.

## Label lama

10 jadi Z01-DMZ, 20 jadi Z02-Client, 99 jadi Z03-SOC, 77 jadi Z04-Analyst, 80 jadi Z05-DC, 84 jadi Z06-DB-Primary, 85 jadi Z07-DB-Backup.

## Belum beres

Dokumen konteks lama masih memakai subnet 99, 77, 80, 84, 85. Desain lab terakhir memakai 30, 40, 50, 60, 70. Tim perlu memilih satu, lalu memperbarui dokumen, aturan OPNsense, dan bukti uji sekaligus.

Istilah VLAN di RPP, materi kuliah, dan menu OPNsense tetap. Itu nama sumber dan fitur, bukan nama zona lab.

English version: [subnet-zones.md](subnet-zones.md)
