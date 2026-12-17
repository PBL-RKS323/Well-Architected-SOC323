# CONTEXT.md — Well Architected SOC 323 (Polibatam PBL)

> **Status:** Development phase (Tailscale mesh).  
> **Project Context:** Politeknik Negeri Batam (PBL). Priority: **Velocity & Functionality > Strict Production Security.**  
> **Owner / Tailnet Admin:** rkspbl323@gmail.com  
> **Last updated:** 2026-12-10 (penamaan zona subnet diperbarui 2026-12-17)
>
> **Istilah jaringan:** segmentasi lab ini adalah zona subnet, bukan VLAN 802.1Q. Tidak ada switch, trunk, atau tag VLAN. Nama resmi Z01-DMZ sampai Z07-DB-Backup ada di [`../zona-subnet.md`](../zona-subnet.md). Subnet dan gateway pada dokumen ini tidak diubah oleh penamaan ulang; perbedaan nomor subnet lama di dokumen ini dengan desain lab terakhir dicatat di dokumen zona subnet untuk direkonsiliasi tim.

---

## 0. AI USAGE CONTRACT — READ FIRST

This file is the **single source of truth** for the SOC 323 project.  
Any AI or engineer must follow these rules:

1. **Do not invent details** not present in this file. If information is missing, ask before generating config/code.
2. **Use section IDs** when referencing context (e.g., “per §6.1”).
3. **Prefer tables and structured output** over prose. Minimize token usage.
4. **Treat “Open Questions” as blockers** — do not silently assume an answer.
5. **Context-aware:** This is an academic PBL. Prioritize functional troubleshooting and basic best-practices over enterprise-grade compliance if they conflict.
6. **Never output production credentials, private keys, or real public IPs.**
7. When generating IaC/config, request only the relevant section to avoid context bloat.
8. If a recommendation conflicts with NIST/OWASP/CIS, flag the trade-off explicitly.

**Canonical variables:**

| Variable | Value |
|---|---|
| Project | Well Architectured SOC 323 (PBL Polibatam) |
| Tailnet owner | `rkspbl323@gmail.com` |
| Web domain example | `eshop.my.id` |
| **Zona subnet utama** | Z01-DMZ, Z02-Client, Z03-SOC, Z04-Analyst, Z05-DC, Z06-DB-Primary, Z07-DB-Backup |
| Firewall | OPNsense on PC1 (Tailscale IP: `100.99.75.119`) |
| SIEM | Wazuh on PC2 / Z03-SOC (`100.99.37.48`) |
| SOAR | Shuffle on PC2 / Z03-SOC |
| Threat Intel | MISP + AbuseIPDB |
| Ticketing | TheHive 5 on PC1 / Z03-SOC (`100.127.35.102`) |
| Log retention | **15 days** (hot 5 + warm 10), replicas=0 |
| Use Cases | 19 MITRE ATT&CK Scenarios (4 Main) |
| Production access | Tailscale (admin) + OpenVPN (employee) |

---

## A. ⚠️ CRITICAL WARNINGS & MITIGATIONS

### A.1 OPNsense Disk & Snapshot Issue
- **Issue:** VM disk is 20 GB (9.2 GB used). "Expand..." button is grayed out.
- **Cause:** The VM likely has a VMware Snapshot.
- **Action:** Delete all snapshots in VMware Snapshot Manager, power off VM, then expand to **40 GB**.

### A.2 Yudha SOC Server Disk Constraint (Resolved via Retention)
- **Issue:** 12.3 GB free inside guest (80 GB total, 67.7 GB used).
- **Action:** Retention reduced to **15 days** (§6.4). Shuffle remains on PC2. Monitor disk weekly. 

### A.3 Credentials (Deferred to Production)
- Passwords were shared in plaintext. **Accepted risk for PBL development.** 
- **Action:** Before final presentation/production, rotate all passwords. OPNsense currently uses HTTP (Port 80) and allows SSH root login. **Change to HTTPS and disable root SSH before demo.**

### A.4 Pasha Guest OS Disks Nearly Full (NEW)
- **Issue:** Windows Server 2025 (DC) is 59.2 GB / 60 GB. Windows 10 is 39.0 GB / 40 GB. 
- **Action:** Expand VM disks immediately (DC to 80 GB, Win10 to 60 GB). Use Windows Disk Management inside the VM to extend.

### A.5 Pedro DB VMs Low RAM (NEW)
- **Issue:** PC5 has 8 GB host RAM. 3 VMs allocated 1 GB each. PostgreSQL with 1 GB RAM will likely OOM.
- **Action:** Enable **Swap Memory (2GB+)** inside Ubuntu for DB1 and DB2. Do not run DB Backup simultaneously with DB Primary.

---

## 1. PROJECT SCOPE & OBJECTIVES

Build a **defensible, segmented, monitored SOC lab** that simulates an enterprise environment:

- Centralized logging and SIEM with Wazuh.
- SOAR automation with Shuffle to reduce alert fatigue.
- Threat intelligence enrichment with MISP + AbuseIPDB.
- Incident management with TheHive 5.
- Web protection with Cloudflare WAF in front of Nginx.
- Network detection with Suricata on OPNsense.
- Zero-trust remote access via Tailscale (dev + production), OpenVPN for employees.
- Legal internal pentesting against lab assets.
- **Deliverables:** Product Monitoring, Security Validation & Automation Platform, Laporan Akhir, Poster, Video Demo dan Presentasi.

**Framework alignment baseline:**

| Framework | Usage in this project |
|---|---|
| NIST CSF 2.0 | Govern, Identify, Protect, Detect, Respond, Recover mapping |
| NIST SP 800-92r1 | Log management, retention, integrity, access control |
| NIST SP 800-207 | Zero Trust Architecture (Tailscale ACL model) |
| OWASP WSTG / ASVS | Web hardening and pentest methodology |
| OWASP CRS via Cloudflare | WAF baseline, paranoia level tuning |
| MITRE ATT&CK | Detection coverage mapping (19 Use Cases) |
| CIS Benchmarks | OS and service hardening |
| Microsoft AD Tier Model | Admin account separation |

---

## 2. TOPOLOGY & ASSET INVENTORY

### 2.1 Physical Hosts

| Host ID | Owner | Physical Role | Notes |
|---|---|---|---|
| PC1 | Ihsan | OPNsense + SOC Analyst VM | Also hosts MISP/TheHive |
| PC2 | Yudha | SOC Server VM | Wazuh native + Shuffle Docker |
| PC3 | Pasha | DC + Windows Client + Kali | Attacker/Pentester VM also here |
| PC4 | Intan | Web Server + Linux Client | Nginx on Ubuntu |
| PC5 | Pedro | Bastion + DB Primary + DB Backup | Admin entry point |

### 2.2 VM & Zona Subnet Matrix

| VM / Service | Host | Zona subnet | Tailscale IP (100.x) | Role | Criticality |
|---|---|---|---|---|---|
| OPNsense (R1) | PC1 | Router | 100.99.75.119 | Firewall, routing, OpenVPN, Suricata | Critical |
| VM SOC Analyst (S2) | PC1 | Z03-SOC | 100.127.35.102 | MISP + TheHive 5 | High |
| VM SOC Server (S1) | PC2 | Z03-SOC | 100.99.37.48 | Wazuh, Shuffle, AbuseIPDB | Critical |
| VM DC (WS1) | PC3 | Z05-DC | 100.101.47.12 | Domain Controller | Critical |
| VM Windows Client (C2) | PC3 | Z02-Client | 100.107.105.124 | Domain-joined endpoint | Medium |
| VM Linux Client (C1) | PC4 | Z02-Client | 100.114.63.59 | Linux endpoint | Medium |
| VM Attacker (Internet) | PC3 | NAT | 100.110.255.71 | Attacker / Pentester | High risk |
| VM Web Server (D1) | PC4 | Z01-DMZ | 100.64.73.19 | Nginx, Cloudflare origin | High |
| VM Bastion (B1) | PC5 | Z05-DC *(plan: Z01-DMZ)* | 100.111.1.25 | SSH jump host | Critical |
| VM DB 1 Primary (DB1) | PC5 | Z06-DB-Primary | 100.120.141.78 | PostgreSQL primary | Critical |
| VM DB 2 Backup (DB2) | PC5 | Z07-DB-Backup | 100.82.201.122 | PostgreSQL backup | Critical |

### 2.3 Network Zones & Subnets

| Zona subnet | Name | Subnet | OPNsense Int | Zone Policy (Default) |
|---|---|---|---|---|
| Z01-DMZ | DMZ | 192.168.10.0/27 | em2 | Deny inbound from others; allow web ingress |
| Z02-Client | Internal | 192.168.20.0/25 | em3 | Deny to Z05-DC/Z06-DB-Primary/Z07-DB-Backup/Z03-SOC unless explicit |
| Z04-Analyst | Analyst | 192.168.77.0/28 | em4 | Restricted to SOC analysts |
| Z05-DC | Server | 192.168.80.0/27 | em5 | Allow AD/Kerberos/LDAP/DNS from Z02-Client and bastion |
| Z06-DB-Primary | DB Primary | 192.168.84.0/27 | em6 | Allow only from Web Server / Bastion |
| Z07-DB-Backup | DB Backup | 192.168.85.0/27 | em7 | Allow only from DB Primary / Bastion |
| Z03-SOC | SOC (LAN) | 192.168.99.0/27 | em1 | Accept logs from agents; deny inbound |

### 2.4 Existing VM Inventory & Software Status

#### PC1 — Ihsan (Lenovo ThinkPad T14 Gen 3, i7-1260P, 15.7 GB RAM, 200.35 GB free)
| VM | Role | vCPU | RAM | Disk | Adapters | Software Status |
|---|---|---|---|---|---|---|
| OPNsense R1 | Firewall / Router | 2 (2x1) | 6144 MB | 20 GB (9.2 GB used) | 8: NAT + 7 host-only | Fully configured |
| SOC Analyst S2 | MISP + TheHive 5 | 4 (2x2) | 6144 MB | 70 GB (28.1 GB used) | Adapter 1 host-only (Z03-SOC), Adapter 2 NAT | **Installed, Unconfigured** |

#### PC2 — Yudha (Lenovo ThinkPad L15 Gen 2a, Ryzen 5 PRO 5650U, 14.83 GB RAM, 62.19 GB free)
| VM | Role | vCPU | RAM | Disk | Adapters | Software Status |
|---|---|---|---|---|---|---|
| SOC Server S1 | Wazuh + Shuffle + AbuseIPDB | 4 (2x2) | 6144 MB | 80 GB (67.7 GB used ⚠️) | NAT + host-only SOC zone | **Wazuh Native Running, Shuffle Docker Running** |

#### PC3 — Pasha (ASUS ExpertBook P1403CVA, i5-13420H, 15.59 GB RAM, 121.9 GB free)
| VM | Role | vCPU | RAM | Disk | Adapters | Software Status |
|---|---|---|---|---|---|---|
| DC WS1 | Windows Server 2025 | 4 (2x2) | 4096 MB | 60 GB (59.2 GB used ⚠️) | NAT + Z05-DC | Installed |
| Windows Client C2 | Windows 10 Pro | 4 (2x2) | 3104 MB | 40 GB (39.0 GB used ⚠️) | NAT + Z02-Client | Installed |
| Kali | Attacker/Pentester | 4 (2x2) | 2560 MB | 40 GB (17.9 GB used) | NAT | Installed |

#### PC4 — Intan (MSI GF63 Thin 10SC, i5-10500H, 15.83 GB RAM, 170.34 GB free)
| VM | Role | vCPU | RAM | Disk | Adapters | Software Status |
|---|---|---|---|---|---|---|
| Web Server D1 | Nginx (DMZ) | 2 (2x1) | 3072 MB | 30 GB (7.1 GB used) | NAT + Z01-DMZ | Installed |
| Linux Client C1 | Ubuntu client | *pending* | *pending* | *pending* | *pending* | *Pending screenshot* |

#### PC5 — Pedro (HP 240R 14 G9, Core 5 120U, 8 GB RAM, 366.7 GB free)
| VM | Role | vCPU | RAM | Disk | Adapters | Software Status |
|---|---|---|---|---|---|---|
| Bastion B1 | SSH jump host | 2 (2x1) | 1024 MB | 15 GB (24.3 MB used) | NAT + Z05-DC | Installed |
| DB Primary DB1 | PostgreSQL | 2 (2x1) | 1024 MB | 30 GB (17.5 MB used) | NAT + Z06-DB-Primary | Installed |
| DB Backup DB2 | PostgreSQL | 2 (2x1) | 1024 MB | 30 GB (*used pending*) | NAT + Z07-DB-Backup | Installed |

---

## 3. USERS, IDENTITIES & ACCESS MODEL

| User | Authentication | Allowed Access | Path |
|---|---|---|---|
| Administrator (Owner) | Tailscale (rkspbl323@gmail.com) + MFA + SSH key | Bastion, then jump to targets | Tailscale → Bastion → SSH/RDP |
| Team Member | Tailscale (own account, joined to owner's tailnet) | Scoped via ACL tags per role | Tailscale → assigned tag → allowed assets |
| Internal Employee | OpenVPN on OPNsense | Only assigned client VM (Z02-Client) | OpenVPN → Z02-Client only |
| Public User | None | HTTPS web only | Internet → Cloudflare WAF → Nginx |
| Attacker | None | Web surface only | Internet → Cloudflare WAF → Nginx |
| Internal Pentester | Tailscale (own account) / Isolated attacker VM | Authorized lab targets only | Isolated attacker VM → controlled targets |

### 3.1 Tailscale Identity & ACL Model
- **Owner account:** `rkspbl323@gmail.com` = tailnet administrator.
- **Team members:** own identity + tag (`tag:dev-yudha`, etc.).
- **ACL (default-deny):**
  ```
  tag:admin    → tag:bastion:22
  tag:bastion  → tag:dc:3389, tag:db:5432, tag:soc:443
  tag:dev-*    → tag:bastion:22
  *            → *: deny
  ```

### 3.2 Bastion Access Model — SSH Local Port Forwarding
| Need | Method | Control |
|---|---|---|
| Linux CLI | `ssh -J bastion user@target` | Key-only; ACL restricts to `tag:admin` / `tag:dev-*` |
| Windows GUI (RDP) | `ssh -L 13389:<DC_IP>:3389 user@bastion` then `mstsc /v:localhost:13389` | RDP bound to localhost; NLA enabled |

### 3.3 Admin Account Separation (Tier Model)
| Tier | Account | Scope | Used On |
|---|---|---|---|
| Tier 0 | `domain-admin` | DC only | Z05-DC only |
| Tier 1 | `server-admin` | Member servers | Server VMs only |
| Tier 2 | `workstation-admin` | Client PCs | Client VMs only |

---

## 4. SECURITY ARCHITECTURE & DATA FLOWS

### 4.1 Ingress Web Flow
`Internet → Cloudflare WAF (OWASP CRS PL1) → Nginx DMZ Z01-DMZ → PostgreSQL Z06-DB-Primary`
- Cloudflare OWASP CRS, start PL1, tune, then PL2.
- Origin IP hidden; Nginx restricted to Cloudflare IP ranges.
- Nginx hardening: TLS 1.2+, HSTS, CSP, `X-Content-Type-Options`, `X-Frame-Options`.

### 4.2 Remote Employee Flow
`Employee laptop → OpenVPN on OPNsense → Z02-Client client VM only`
- Split tunneling: disabled.

### 4.3 Admin Flow
`Admin laptop → Tailscale → Bastion (Z05-DC) → SSH/RDP to target`
- OPNsense Tailscale IP: `100.99.75.119`.

### 4.4 SOC / Detection Flow
`Endpoints → Wazuh agent → Wazuh manager Z03-SOC (s1: 100.99.37.48) → Shuffle → Telegram / AbuseIPDB / TheHive (s2: 100.127.35.102)`

---

## 5. TECHNOLOGY STACK & RESPONSIBILITIES

| Tool | Location | Function | Notes |
|---|---|---|---|
| OPNsense | PC1 | Firewall, router, OpenVPN, Suricata, NTP Server | Default-deny; Suricata IDS; log to Wazuh via UDP |
| Tailscale | All VMs (dev) | Zero-trust access | ACL tags; MFA; hub-and-spoke |
| OpenVPN | OPNsense | Employee remote access | Cert-based; split tunnel off |
| Cloudflare | Edge | WAF, DNS, DDoS | OWASP CRS PL1; origin lock; **Logpush → Wazuh** |
| Wazuh | PC2 / Z03-SOC | SIEM, HIDS, FIM, SCA | Native; agents on endpoints; 15-day ISM |
| Shuffle | PC2 / Docker | SOAR | Approval gate; allowlist; TTL |
| MISP | PC1 / Z03-SOC | Threat intel | Feed ingestion; IOC export |
| TheHive 5 | PC1 / Z03-SOC | Ticketing | RBAC; templates; Shuffle API |
| AbuseIPDB | API from Shuffle | IP reputation | API key in secret store |
| Nginx | PC4 / Z01-DMZ | Web server | Hardened; Cloudflare-only origin |
| PostgreSQL | PC5 / Z06-DB-Primary & Z07-DB-Backup | Primary + backup DB | LUKS-encrypted disk; TLS |
| Suricata | OPNsense | IDS | EVE JSON → Wazuh |
| Wazuh agent | See §6.1 | Collection | One per endpoint |
| Telegram Bot | Shuffle | 2-way notify | Token in secret store; Level 10+ only |

---

## 6. TELEMETRY ARCHITECTURE — WAZUH

### 6.1 Wazuh Agent Placement (P0 Baseline)
| Asset | Method | Priority | Logs |
|---|---|---|---|
| OPNsense | Suricata EVE JSON via syslog (UDP 514) | P0 | `filterlog`, `eve.json` |
| Windows DC | Agent + Sysmon | P0 | Security, System, Sysmon |
| Windows Client | Agent + Sysmon | P0 | Security, Sysmon |
| Web Server Nginx | Agent | P0 | Access, error, auth |
| Bastion | Agent | P0 | `auth.log`, sudo |
| DB Primary | Agent | P0 | PostgreSQL logs, `auth.log` |
| DB Backup | Agent | P1 | PostgreSQL logs, backup logs |
| Cloudflare | **Logpush** → Wazuh | P0 | WAF events, HTTP requests |
| Linux Client | Agent + auditd | P1 | `auth.log`, `auditd` |
| SOC Analyst | Agent | P1 | App logs, `auth.log` |

### 6.2 Cloudflare Log Ingestion
Use **Logpush** (Primary) or Logpull (Fallback). Use scoped API Token, never Global API Key.

### 6.3 Log Sources (P0)
OPNsense `filterlog`, Suricata `eve.json`, OpenVPN logs, Windows Security (4624/4625/4672/4720/4768/4769), Sysmon (1/3/7/8/10/11/13/22), Linux `auth.log`/`auditd`, Nginx access/error, PostgreSQL logs, Cloudflare WAF, MISP/TheHive logs.

### 6.4 Retention & Integrity (15 Days)
- **NTP:** OPNsense as central NTP server.
- **Transport:** Wazuh agent 1514/TCP encrypted; syslog UDP 514.
- **ISM Policy:** Hot phase 5 days → Warm phase 10 days → **Delete at day 15**.
- **Replicas:** 0 (single node).

---

## 7. SECURITY CONTROLS & FRAMEWORK MAPPING

### 7.1 NIST CSF 2.0 Quick Map
Govern (This doc), Identify (Asset inventory), Protect (Segmentation, WAF), Detect (Wazuh, Suricata), Respond (Shuffle), Recover (Restore drills).

### 7.2 OWASP Web Hardening
- [ ] Cloudflare OWASP CRS PL1, tuned
- [ ] Origin locked to Cloudflare IPs
- [ ] TLS 1.2+, HSTS, CSP, X-Content-Type-Options
- [ ] Rate limits, no default pages
- [ ] WAF logs → Wazuh (Logpush)

### 7.3 MITRE ATT&CK Initial Coverage
*(Refer to Section 16.3 for full 19 Use Cases)*
Recon (Suricata), Initial Access (WAF), Execution (Sysmon 1), Persistence (Sysmon 11/13), PrivEsc (Win 4672), Lateral (OPNsense filterlog).

### 7.4 SOAR Active Response
- **Default dry-run:** Yes.
- **Approval gate:** Human approval before block.
- **Playbook Sequence:** Alert (Wazuh, Severity 10+) → Enrich (MISP + AbuseIPDB) → Allowlist check → Approval gate → Block (OPNsense/Cloudflare) → Log to TheHive → Notify Telegram → TTL/auto-unblock.

---

## 8. DATA PROTECTION & ENCRYPTION
| Policy | Decision |
|---|---|
| Log retention | 15 days (ISM) |
| Indexer replicas | 0 |
| DB encryption | LUKS on Linux |
| Backup encryption | Yes |

---

## 9. IMPLEMENTATION PHASES
0. Baseline docs.
1. Core SIEM (Wazuh + agents).
2. Network sensors (Suricata → Wazuh).
3. SOAR (Shuffle w/ approval gate).
4. Threat intel (MISP + AbuseIPDB).
5. Web protection (Cloudflare + Nginx).
6. Pentest & tuning.
7. Production (Tailscale subnet router).

---

## 10. HARDWARE & RESOURCE ALLOCATION

### 10.1 Summary
| Host | CPU | RAM | Free Disk | Hosted VMs | Feasibility |
|---|---|---|---|---|---|
| PC1 (Ihsan) | i7-1260P | 15.7 GB | 200 GB | OPNsense + SOC Analyst | ⚠️ OPNsense disk near full |
| PC2 (Yudha) | Ryzen 5 5650U | 14.8 GB | 62 GB | SOC Server | ⚠️ Guest disk 12.3 GB free |
| PC3 (Pasha) | i5-13420H | 15.6 GB | 121.9 GB | DC, Win 10, Kali | ⚠️ Guest OS disks full |
| PC4 (Intan) | i5-10500H | 15.8 GB | 170 GB | Web Server + Linux Client | ✅ |
| PC5 (Pedro) | Core 5 120U | 8 GB | 366.7 GB | Bastion + DB Primary + DB Backup | ⚠️ RAM tight |

### 10.2 Resource Recommendations
| Host | VM | vCPU | RAM | Disk |
|---|---|---|---|---|
| PC1 | OPNsense | 2 | 6 GB | 40 GB (fix snapshot) |
| | SOC Analyst | 4 | 6 GB | 70 GB |
| PC2 | SOC Server | 4 | 6 GB | 80 GB |
| PC3 | DC | 4 | 4 GB | 80 GB (expand) |
| | Win Client | 4 | 3 GB | 60 GB (expand) |
| | Kali | 4 | 2.5 GB | 40 GB |
| PC4 | Web Server | 2 | 3 GB | 30 GB |
| | Linux Client | 2 | 4 GB | 30 GB |
| PC5 | Bastion | 2 | 1 GB | 15 GB |
| | DB Primary | 2 | 1 GB (+Swap) | 30 GB |
| | DB Backup | 2 | 1 GB (+Swap) | 30 GB |

---

## 11. KNOWN RISKS & CRITIQUES

| # | Risk | Impact | Recommendation |
|---|---|---|---|
| 1 | **PC2 SOC disk 12.3 GB free** | Disk exhaustion | 15-day ISM policy |
| 2 | **OPNsense disk 1.2 GB free** | Firewall crash | Delete snapshots, expand to 40 GB |
| 3 | **Credentials shared in chat** | Compromise | Rotate before final presentation |
| 4 | **Penomoran ulang zona subnet on hold** | Rules mismatch | Pertahankan subnet lama Z05-DC, Z06-DB-Primary, Z07-DB-Backup, Z03-SOC sampai rekonsiliasi selesai |
| 5 | **DHCP Range Mismatch (OPNsense)** | Clients in LAN don't get IP | Fix Dnsmasq DHCP range to include LAN (Z03-SOC) |
| 6 | **OpenVPN missing DB2 route** | VPN clients can't reach DB2 | Add 192.168.85.0/27 to OpenVPN push |
| 7 | **Suricata -> Wazuh log drop** | 0 messages processed in Wazuh | Check Tailscale connectivity and UDP 514 |
| 8 | **OPNsense Web GUI is HTTP** | Credentials sent in cleartext | Change to HTTPS (Port 443) |
| 9 | **PC5 8 GB RAM, 3 VMs** | OOM on DBs | Enable Swap on DB VMs |
| 10 | **Attacker VM same host as DC** | L2 exposure | Isolate on NAT |
| 11 | **PC3 DC & Win10 disks full** | OS crash | Expand to 80GB and 60GB |
| 12 | **No Sysmon** | Blind to injection | Deploy Sysmon |
| 13 | **Suricata Cron disabled** | Rules outdated | Enable Cron "ids rule updates" |

---

## 12. OPEN QUESTIONS & PENDING ITEMS

| # | Question | Status |
|---|---|---|
| 1 | RPP & penomoran ulang zona subnet | ✅ Resolved |
| 2 | OPNsense Disk Expand | ⚠️ Delete snapshots, Expand to 40 GB |
| 3 | Yudha SOC disk remediation | ✅ Mitigated with 15-day retention |
| 4 | Pasha VM Specs | ✅ Resolved |
| 5 | Pasha VM Disk Expand | 🔴 Action: Expand DC to 80GB, Win10 to 60GB |
| 6 | Pedro VM Specs | ✅ Resolved |
| 7 | Intan Linux Client Spec | 🟡 Pending |
| 8 | Sysmon Config Pack | 🟡 Choose SwiftOnSecurity vs olafhartong |
| 9 | DB Backup Placement | ✅ Resolved (On-demand) |

---

## 13. GLOSSARY
*(Standard terms: SOC, SIEM, SOAR, WAF, IDS/IPS, DMZ, DC, FIM, ISM, ACL, NLA, TDE, LUKS, TTL, RPP, RBAC)*

---

## 14. AI OUTPUT PREFERENCES
- Default output: **tables, YAML/JSON, bullet steps**.
- Wazuh rules: rule ID, level, `if_sid`, `match`, MITRE mapping.
- Shuffle playbooks: trigger, enrichment, approval gate, decision, block, rollback, notification, error handling.
- Firewall rules: source, destination, port, protocol, log flag, description.

---

## 15. CHANGE LOG

| Date | Change |
|---|---|
| 2026-12-10 (a) | Initial merge |
| 2026-12-10 (b) | Merge VM inventory; add §A warnings |
| 2026-12-10 (c) | PBL context, 15-day retention, penomoran ulang zona subnet disetujui |
| 2026-12-10 (d) | Pasha VM Specs |
| 2026-12-10 (e) | RPP Data (Section 16) |
| 2026-12-10 (f) | Pedro VM Specs |
| 2026-12-10 (g) | Removed OPNsense Audit Dump per user request. Kept critical warnings in §A and §11. |

---

## 16. ACADEMIC CONTEXT & PBL ALIGNMENT (RPP DATA)

### 16.1 Project Identity & Timeline
- **Project ID:** PBL RKS-323
- **Duration:** 1 Semester / 14 Weeks / Ganjil 2026/2027.
- **Outcomes:** Product Monitoring, Platform, Final Report, Poster, Video Demo, Presentation.

### 16.2 Team Members & Roles
| Name | NIM | Role in Project |
|---|---|---|
| Yudha Pratama | 4332501045 | Ketua Tim & SOC Engineer (Wazuh, Shuffle, Cloudflare API) |
| Pedro Juanda Sebayang | 4332501040 | Backend & DB Admin (PostgreSQL, Bastion) |
| Ihsan Alfareno | 4332501048 | Network Security & SOC Analyst (OPNsense, Suricata, MISP, TheHive) |
| Ripasha Alvarisi Lirawanda | 4332501054 | System Analyst & Pentester (Win Server 2025, Win 10, Kali) |
| Intan Sri Diana | 4332501057 | Frontend & DMZ Admin (Nginx, UI/UX, Linux Client) |

### 16.3 The 19 Use Cases (MITRE ATT&CK Mapping)
*Primary demonstration focuses on UC-01, UC-02, UC-03, and UC-04.*

**Web Application Attacks:**
- **UC-01 (High): SQL Injection.** Nginx DMZ.
- **UC-05 (Medium): Cross-Site Scripting (XSS).** Nginx DMZ.
- **UC-06 (Critical): Command Injection.** Nginx DMZ.
- **UC-07 (High): Directory Traversal.** Nginx DMZ.

**Network & Perimeter:**
- **UC-02 (High): Brute Force (SSH/RDP).** Linux/Windows.
- **UC-04 (Medium): Port Scanning.** Suricata/Nmap.
- **UC-08 (Critical): Malicious IP Connection.** MISP.
- **UC-09 (Medium): ICMP Flood.** hping3.

**Windows Endpoint:**
- **UC-03 (Critical): Malware EICAR.**
- **UC-10 (High): Suspicious PowerShell.**
- **UC-11 (High): Privilege Escalation (Event 4672).**
- **UC-12 (High): Persistence via New Service (Event 7045).**
- **UC-13 (High): Account Manipulation (Event 4720/4732).**

**Linux Endpoint:**
- **UC-14 (Critical): FIM on Critical Files (/etc/passwd).**
- **UC-15 (High): Sudo Abuse.**
- **UC-16 (Critical): Reverse Shell Detection.**
- **UC-17 (High): Cronjob Persistence.**
- **UC-18 (Medium): Malicious File Download.**
- **UC-19 (High): SSH Brute Force (Linux).**

### 16.4 Course Mappings (Mata Kuliah PBL)
| Code | Course Name |
|---|---|
| **RKS301** | Dasar Operasi Keamanan Siber |
| **RKS302** | Interkoneksi Jaringan |
| **RKS303** | Dasar Pertahanan Jaringan |
| **RKS304** | Dasar-Dasar Web |
| **RKS305** | Pengembangan dan Operasi Perangkat Lunak |

### 16.5 Timeline (14 Weeks)
W1-2: Planning & VLSM. W3-4: Milestone 1. W5-6: Wazuh & Agents. W7: Mid-term. W8-9: Custom Rules (UC-01, UC-02). W10-11: MISP, UC-03, UC-04, 15 other UCs. W12: Shuffle SOAR, TheHive. W13: Milestone 4. W14: Final Demo.

### 16.6 Project Risks (HIRARC/IBPR)
1. High Resource Load (Extreme).
2. Routing/IP Conflict (High).
3. Connection Drop/VM Crash (High).
4. Clock Drift (High).
5. Rule Tuning/Fatigue (High).
6. Workload Pile-up (High).
7. Version Conflict/Overwrite (High).
