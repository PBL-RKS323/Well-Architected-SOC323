# Indeks infrastruktur SOC

Dokumen ini indeks bukti dan konfigurasi aman. Isi folder ini bukan bukti bahwa seluruh lab sudah berjalan end to end.

## Arsitektur yang direncanakan
- DMZ VLAN 10 `192.168.10.0/27`, Internal VLAN 20 `192.168.20.0/25`, Server VLAN 80 `192.168.80.0/27`, Database VLAN 84/85, dan SOC VLAN 99 `192.168.99.0/27`.
- OPNsense sebagai router dan firewall, Suricata untuk IDS, Wazuh untuk SIEM, TheHive untuk triage, MISP untuk threat intel, Shuffle untuk SOAR, dan Bastion plus Tailscale ACL untuk akses admin.
- Detail konteks ada di `docs/context/01-context-umum.md`, `02-context-rpp.md`, dan `04-context-opnsense.md`.

## Artefak di repository
| Artefak | Status |
|---|---|
| `infra/iac/wazuh/wazuh_ecommerce_rules.xml` | Rule aplikasi e-commerce tersedia; pemasangan dan hasil alert di manager belum terbukti dari repo |
| `docs/context/04-context-opnsense.md` | Audit konfigurasi OPNsense yang disuplai tim; pengiriman Suricata ke Wazuh belum terbukti |
| Log aplikasi `logs/security.log` | Format timestamp WIB, level, event, IP, user, status; rotasi aplikasi tersedia |
| `docs/RUNBOOK_INSIDENT.md` | Runbook umum aplikasi |

## Use case demo prioritas
UC-01 SQL Injection, UC-02 Brute Force, UC-03 EICAR, dan UC-04 Port Scanning. Bukti yang dibutuhkan untuk tiap use case: waktu ISO 8601 WIB, sumber log, rule atau decoder, alert Wazuh, tiket TheHive bila ada, tindakan Shuffle bila ada, dan hasil akhir. Jangan mengisi bukti dari rencana.

## Belum terbukti dari repository
- Versi persis OPNsense, Suricata, Wazuh, TheHive, MISP, dan Shuffle di lab.
- Decoder Wazuh khusus aplikasi dan bukti log aplikasi masuk ke manager.
- Bukti Suricata OPNsense masuk ke Wazuh.
- Hasil uji 19 use case MITRE ATT&CK.
- KPI dashboard dan hasil rehearsal serangan tim lain.
