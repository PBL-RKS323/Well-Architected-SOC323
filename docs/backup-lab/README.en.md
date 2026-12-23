# SOC 323 Backup Lab

Status as of 23 December 2026. This document covers the backup lab only and is separate from the main lab. Nothing here changes the main lab status.

Indonesian version: [README.md](README.md)

## Summary

The backup lab is built with 12 VMs across two lab PCs, mon6 and mon3. Every VM has an initial snapshot. Wazuh, MISP, TheHive, Shuffle, Telegram notifications, and AbuseIPDB are installed. Ten Wazuh agents are Active. The Wazuh alert chain to Shuffle, TheHive, and Telegram is proven.

## VMs on mon6

| VM | Role | Status |
|---|---|---|
| r1-backup | OPNsense, zone gateway | Online, syslog and Suricata proven, stage snapshot taken |
| s1-backup | Wazuh and Shuffle | Online, post-Wazuh snapshot taken |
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

## OPNsense r1-backup

- Floating Pass rules from the Tailscale network `100.64.0.0/10` to This Firewall on ports 443 and 22. GUI and SSH over Tailscale still work after the firewall is enabled again.
- Syslog forwarding to Wazuh on s1-backup is proven. A rule 5715 event from r1-backup reached Wazuh.
- Suricata 8.0.6 runs in IDS mode on the WAN and LAN interfaces with 38,261 active ET Open rules. IPS mode and dropping are not used yet.
- Stage snapshot: `r1-backup-syslog-suricata`.
- Note: the OPNsense template engine is broken by a python and expat mismatch in this firmware, so GUI rule updates will likely fail. Rules were downloaded manually and proven working. Firmware update is not done yet.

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

## Shuffle and alert automation

- Shuffle 2.3.0 on s1-backup with Docker, GUI https://100.110.21.41:3443
- The `Wazuh Alert Receiver` workflow receives Wazuh alerts at level 10 and above. Workflow execution is proven FINISHED, not only webhook receipt.
- A TheHive alert was created from Shuffle. TheHive organization `SOC323`, service user `shuffle@soc323.local`. The example alert came from rule 5712 on web-backup, status New, not promoted to a case yet.
- Telegram notifications through the @soc323_bot bot to the group are proven. Wazuh alert messages reached the group.
- AbuseIPDB is installed as an action after Telegram and the action runs. Note: on a rule 2502 alert the follow-up message said srcip was empty or invalid, so the srcip field extraction needs fixing before public IP scores are really checked.
- All passwords, tokens, and API keys are stored outside this repository and are not recorded here.

## Status checklist

- [x] 12 VMs installed with initial snapshots
- [x] Wazuh 4.14.12 and 10 Active agents
- [x] MISP and TheHive on Docker
- [x] OPNsense syslog to Wazuh and Suricata IDS
- [x] Shuffle receives Wazuh level 10+ alerts, execution FINISHED
- [x] TheHive alert created from Shuffle
- [x] Telegram group notification proven
- [x] AbuseIPDB installed and its action runs
- [ ] MISP and TheHive Test/Add integration
- [ ] AbuseIPDB srcip field fix
- [ ] Nginx on web-backup
- [ ] PostgreSQL and backup database replication
- [ ] dc-backup AD promotion, wc-backup domain join, and GPO
- [ ] Honeypot service
- [ ] TheHive HTTPS
- [ ] UC-01 to UC-04 evidence
- [ ] Backup lab IaC
- [ ] SIAP, logbook, and backlog updated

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

- MISP and TheHive integration has not been tested with Test and Add.
- The AbuseIPDB srcip field needs fixing, empty on rule 2502 for example.
- Nginx on web-backup is not set up yet.
- PostgreSQL and replication on the backup databases are not set up yet.
- dc-backup is not promoted to domain controller yet, wc-backup has not joined a domain yet, and GPO is not set up yet.
- The honeypot service is not set up yet.
- TheHive is still HTTP, HTTPS is not set up.
- The OPNsense firmware update is not done yet.
- UC-01 to UC-04 evidence is not produced yet.
- Backup lab IaC is not created yet.
- SIAP, logbook, and backlog are not updated yet.
