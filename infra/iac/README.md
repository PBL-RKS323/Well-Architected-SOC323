# IaC SOC 323

Mulai dicicil 18 Desember 2026 12.24 WIB untuk bahan logbook dan backlog.
Isinya konfigurasi yang sudah terbukti di lab, dibekukan supaya bisa
diterapkan ulang. Tanpa secret: password, token, dan kunci privat tidak
pernah masuk repo. Nilai rahasia diisi dari password manager tim atau
Ansible Vault di mesin operator.

English version: [README.en.md](README.en.md)

## Isi

| Bagian | File | Target |
|---|---|---|
| Zona OPNsense | `scripts/opnsense-verify.sh` | r1, Z01 sampai Z07 |
| Wazuh dan Shuffle | `playbooks/s1-wazuh-shuffle.yml` | s1, Z03-SOC |
| MISP dan TheHive | `playbooks/s2-misp-thehive.yml` | s2, Z04-Analyst |
| GPO dan audit DC | `scripts/windows-dc-audit-gpo.ps1` | WS1-DC, Z05-DC |
| Agent dan SSH client | `scripts/windows-client-wazuh-ssh.ps1` | SOC-CLIENT-01, Z02-Client |
| Variabel contoh | `group_vars/all.example.yml`, `inventory.example.ini` | semua |

Zona adalah zona subnet, bukan VLAN: tidak ada switch, trunk, atau tag
802.1Q. Nama zona dipakai apa adanya di semua file.

## Persiapan

1. Salin `inventory.example.ini` menjadi `inventory.ini`, isi alamat
   manajemen tiap host. File salinan tidak ikut ter-commit.
2. Salin `group_vars/all.example.yml` menjadi `group_vars/all.yml`,
   sesuaikan variabel. Kunci publik SSH boleh diisi, kunci privat jangan.
3. Pastikan login SSH key-only jalan ke tiap host sebelum apply.
   Jangan matikan akses yang sedang dipakai sebelum sesi baru terbukti.

## Apply

Cek dulu, tanpa mengubah apa pun:

```bash
ansible-playbook -i inventory.ini site.yml --check --diff
sh scripts/opnsense-verify.sh
```

Terapkan per bagian, satu host satu waktu:

```bash
ansible-playbook -i inventory.ini playbooks/s1-wazuh-shuffle.yml
ansible-playbook -i inventory.ini playbooks/s2-misp-thehive.yml
```

Windows, dari PowerShell administrator di host-nya, `-WhatIf` untuk cek:

```powershell
.\scripts\windows-dc-audit-gpo.ps1 -WhatIf
.\scripts\windows-dc-audit-gpo.ps1
.\scripts\windows-client-wazuh-ssh.ps1 -WhatIf
.\scripts\windows-client-wazuh-ssh.ps1
```

OPNsense hanya verifikasi secara bawaan. Ganti nama interface dari
label VLAN lama ke nama zona hanya dengan `APPLY=1`, dan skrip membuat
backup `config.xml` dulu:

```bash
APPLY=1 sh scripts/opnsense-verify.sh
```

## Verifikasi

- OPNsense: tujuh gateway zona hidup, GUI HTTPS, SSH key-only,
  Suricata jalan di semua interface zona.
- s1: `wazuh-manager`, `wazuh-indexer`, `wazuh-dashboard`, Filebeat
  aktif, Shuffle HTTPS, agent DC dan client terhubung.
- s2: container MISP dan TheHive healthy, HTTPS menjawab, UFW aktif,
  backup harian terjadwal.
- DC: GPO SOC323-Baseline terlink dan terapply, audit Logon, Process
  Creation, Account Lockout aktif.
- Client: login domain dan lokal terbukti di console, Wazuh agent
  Running, SSH key-only, keyboard ENG US. Snapshot baru hanya sesudah
  login terbukti.

## Batas jujur

- Ini cicilan pertama, bukan IaC lengkap. Instalasi awal Wazuh, MISP,
  TheHive, dan domain tetap manual; yang dibekukan di sini adalah
  hardening dan konfigurasi sesudahnya.
- Firmware OPNsense dan update Windows tidak diotomatiskan. Update
  Windows client pernah merusak boot pada 17 Desember 2026, jadi update
  hanya sesudah snapshot.
- Alamat MISP di admin TheHive dan workflow Shuffle ke TheHive dan
  Telegram masih perlu uji ujung ke ujung.
