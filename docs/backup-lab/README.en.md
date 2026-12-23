# SOC 323 Backup Lab

Status as of 23 December 2026. This document covers the backup lab only and is separate from the main lab. Nothing here changes the main lab status.

Indonesian version: [README.md](README.md)

## Summary

The backup lab is built with 12 VMs across two lab PCs, mon6 and mon3. Every VM has an initial snapshot. Wazuh, MISP, and TheHive are installed. Ten Wazuh agents are Active.

## VMs on mon6

| VM | Role | Status |
|---|---|---|
| r1-backup | OPNsense, zone gateway | Online, initial snapshot taken |
| s1-backup | Wazuh manager, indexer, dashboard | Online, post-Wazuh snapshot taken |
| s2-backup | MISP and TheHive on Docker | Online, post-MISP and TheHive snapshot taken |
| bastion-backup | Bastion | Online, initial snapshot taken |
| honeypot-backup | Honeypot | Online, initial snapshot taken |
| linux-client-backup | Linux client | Online, initial snapshot taken |

## VMs on mon3

| VM | Hostname | Role | Status |
|---|---|---|---|
| dc-backup | WS1-DC-BACK | Windows Server, future domain controller | Online, initial snapshot taken |
| wc-backup | SOC-CLIENT-BACK | Windows 11 Pro client | Online, initial snapshot taken |
| db-primary-backup | db-primary-backup | Primary database | Online, initial snapshot taken |
| db-backup-backup | db-backup-backup | Backup database | Online, initial snapshot taken |
| web-backup | web-backup | Web server | Online, initial snapshot taken |
| attacker-backup | attacker-backup | Kali Linux, user hacker, outside Tailscale | Desktop verified, initial snapshot taken |

## Wazuh

- Wazuh 4.14.12 all-in-one on s1-backup.
- Dashboard: https://100.110.21.41
- Ten agents Active with IDs 000 to 009.
- Agent names match VM names: s1-backup, dc-backup, s2-backup, bastion-backup, wc-backup, honeypot-backup, db-primary-backup, linux-client-backup, db-backup-backup, and web-backup.
- The dashboard lists nine agents because the manager local agent s1-backup with ID 000 is not shown in the Agents list.

## MISP and TheHive

- Docker on s2-backup.
- MISP v3.0.1: https://100.75.214.29:8443
- TheHive 5.2.16: http://100.75.214.29:9000
- Image versions are pinned, no floating latest.
- GUI ports bind only to the Tailscale and zone IPs.
- Admin passwords are stored outside this repository and are not recorded here.

## Incident note

- db-primary-backup hung once with kernel task blocked messages. The VM was rebooted and recovered. SSH, zone IP, and Tailscale were verified again.

## Not done yet

- r1-backup syslog forwarding to Wazuh is not set up.
- MISP and TheHive integration has not been tested with Test and Add.
- TheHive is still HTTP, HTTPS is not set up.
- dc-backup is not promoted to domain controller yet.
- wc-backup has not joined a domain yet.
- PostgreSQL and replication on the backup databases are not set up yet.
- UC-01 to UC-04 evidence is not produced yet.
