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

## Snapshot per stage

Snapshots are version control for the VMs. Take a snapshot after a stage is proven working, before the next major change. If the next configuration breaks, revert to the last proven stage snapshot.

Naming rule: `vm-stage`, for example `r1-backup-syslog-suricata`, `s1-backup-wazuh-awal`, and `s2-backup-misp-thehive-awal`.

| VM | Snapshot | Proven stage |
|---|---|---|
| All 12 VMs | `*-awal` | OS installed, initial networking, initial snapshot |
| bastion-backup | `bastion-backup-awal` | Initial bastion |
| linux-client-backup | `linux-client-backup-awal` | Initial Linux client |
| s1-backup | `s1-backup-wazuh-awal` | Wazuh installed |
| s2-backup | `s2-backup-misp-thehive-awal` | MISP and TheHive installed |
| r1-backup | `r1-backup-zona-beres` | OPNsense zone IPs done |
| r1-backup | `r1-backup-syslog-suricata` | Syslog to Wazuh and Suricata IDS proven |

Take a snapshot in VMware:

1. Select the VM and make sure the stage is proven.
2. VM menu, Snapshot, Take Snapshot.
3. Use the `vm-stage` name pattern, then Take Snapshot.
4. Record the snapshot name in this document.

Revert to a snapshot:

1. Power off or pause the VM if VMware asks.
2. VM menu, Snapshot, Snapshot Manager.
3. Select the last proven stage snapshot, then Go To or Revert.
4. Power on the VM and verify its services again.

Snapshots use host disk. For example, mon6 free disk dropped from 84.4 GB to 78.4 GB after the `r1-backup-syslog-suricata` snapshot. Clean up old snapshots after Milestone 5. Do not delete the last proven stage snapshot.

## Not done yet

- r1-backup syslog forwarding to Wazuh and Suricata IDS are proven.
- MISP and TheHive integration has not been tested with Test and Add.
- TheHive is still HTTP, HTTPS is not set up.
- dc-backup is not promoted to domain controller yet.
- wc-backup has not joined a domain yet.
- PostgreSQL and replication on the backup databases are not set up yet.
- UC-01 to UC-04 evidence is not produced yet.
