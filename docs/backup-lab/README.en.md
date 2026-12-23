# SOC 323 Backup Lab

Status as of 23 December 2026. This document covers the backup lab only and is separate from the main lab. Nothing here changes the main lab status.

Indonesian version: [README.md](README.md)

## Summary

The backup lab is built with 12 VMs across two lab PCs, mon6 and mon3. Every VM has an initial snapshot. Wazuh, MISP, TheHive, Shuffle, Telegram notifications, AbuseIPDB, nginx, PostgreSQL, Cowrie, and Active Directory are installed. Ten Wazuh agents are Active. The Wazuh alert chain to Shuffle, TheHive, and Telegram is proven, and the MISP to TheHive integration is proven.

## VMs on mon6

| VM | Role | Status |
|---|---|---|
| r1-backup | OPNsense, zone gateway | Online, syslog and Suricata proven, stage snapshot taken |
| s1-backup | Wazuh and Shuffle | Online, post-Wazuh snapshot taken |
| s2-backup | MISP and TheHive on Docker | Online, post-MISP and TheHive snapshot taken |
| bastion-backup | Bastion | Online, initial snapshot taken |
| honeypot-backup | Cowrie honeypot | Online, Cowrie and isolation proven, stage snapshot taken |
| linux-client-backup | Linux client | Online, initial snapshot taken |

## VMs on mon3

| VM | Hostname | Role | Status |
|---|---|---|---|
| dc-backup | WS1-DC-BACK | soc323.local domain controller | Online, AD and GPO proven, stage snapshot taken |
| wc-backup | SOC-CLIENT-BACK | Windows 11 Pro domain client | Online, domain join and client GPO proven, stage snapshot taken |
| db-primary-backup | db-primary-backup | PostgreSQL primary | Online, streaming replication proven, stage snapshot taken |
| db-backup-backup | db-backup-backup | PostgreSQL standby | Online, replication and pg_dump proven, stage snapshot taken |
| web-backup | web-backup | nginx web server | Online, HTTP 200 and Wazuh logs proven, stage snapshot taken |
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
- The MISP to TheHive integration is proven. The connection test succeeded, the `MISP-SOC323` server is saved, the sync interval is 5 minutes, and MISP test event ID 1 was imported as a TheHive alert.

## Shuffle and alert automation

- Shuffle 2.3.0 on s1-backup with Docker, GUI https://100.110.21.41:3443
- The `Wazuh Alert Receiver` workflow receives Wazuh alerts at level 10 and above. Workflow execution is proven FINISHED, not only webhook receipt.
- A TheHive alert was created from Shuffle. TheHive organization `SOC323`, service user `shuffle@soc323.local`. The example alert came from rule 5712 on web-backup, status New, not promoted to a case yet.
- Telegram notifications through the @soc323_bot bot to the group are proven. Wazuh alert messages reached the group.
- AbuseIPDB is installed as an action after Telegram and the action runs. Note: on a rule 2502 alert the follow-up message said srcip was empty or invalid, so the srcip field extraction needs fixing before public IP scores are really checked.
- All passwords, tokens, and API keys are stored outside this repository and are not recorded here.

## Web, database, and honeypot

- Nginx on web-backup is healthy, HTTP 200 locally and from s1-backup. Nginx logs reach Wazuh, and a 404 test triggered rule 31101. Snapshot `web-backup-nginx-awal`.
- PostgreSQL 18.7 runs on db-primary-backup and db-backup-backup. Streaming replication from primary to standby over Tailscale is proven: a test row on the primary appeared on the backup, inserts on the backup are rejected as read-only, and a daily pg_dump is scheduled with one dump proven. Replication does not use the zone path yet because VMnet does not span PCs. Snapshots `db-primary-backup-postgres-awal` and `db-backup-backup-postgres-awal`.
- The Cowrie honeypot on honeypot-backup runs on port 2222 SSH and 2223 Telnet, while the VM's real SSH stays on port 22. A test from bastion-backup was recorded and Wazuh rule 100101 fired. nftables isolation is proven: input defaults to drop, only management SSH over Tailscale and the honeypot ports are open. Snapshot `honeypot-backup-cowrie-awal`.

## Active Directory and GPO

- The backup lab domain is `soc323.local`, different from the main lab `ws1.local` so the forests do not collide. dc-backup is the first domain controller with DNS.
- The `SOC323` OU contains `Users`, `Workstations`, and `Servers`. User `analyst1@soc323.local` is enabled and in the `SOC Analysts` group.
- Domain password policy: complexity on, minimum 12 characters, history 5, lockout after 5 attempts for 15 minutes.
- GPO `SOC323-Baseline` is linked to the domain root: logon, logoff, account lockout, and special logon auditing, 600-second screen lock with password, and a 1 GB Security log. The GPO is proven Applied on the DC, and wc-backup computer policy updated successfully after the `.soc323.local` NRPT rule was pointed at the DC.
- wc-backup joined the `soc323.local` domain. Client SSH returned after the OpenSSH firewall rule was given the Domain profile.
- The domain, DSRM, and analyst1 passwords are stored only on the DC in `C:\ProgramData\SOC323`; their values are not recorded here.
- Snapshots `dc-backup-ad-awal` and `wc-backup-domain-awal`.

## Status checklist

- [x] 12 VMs installed with initial snapshots
- [x] Wazuh 4.14.12 and 10 Active agents
- [x] MISP and TheHive on Docker
- [x] OPNsense syslog to Wazuh and Suricata IDS
- [x] Shuffle receives Wazuh level 10+ alerts, execution FINISHED
- [x] TheHive alert created from Shuffle
- [x] Telegram group notification proven
- [x] AbuseIPDB installed and its action runs
- [x] MISP and TheHive Test/Add integration, test event imported
- [ ] AbuseIPDB srcip field fix
- [x] Nginx on web-backup HTTP 200, logs reach Wazuh
- [x] PostgreSQL and backup database streaming replication
- [x] dc-backup AD promotion, wc-backup domain join, and GPO
- [x] Cowrie honeypot service and isolation
- [ ] TheHive HTTPS
- [ ] Analyst accounts per member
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
| web-backup | `web-backup-nginx-awal` | Nginx HTTP 200 and Wazuh logs proven |
| db-primary-backup | `db-primary-backup-postgres-awal` | PostgreSQL primary and replication proven |
| db-backup-backup | `db-backup-backup-postgres-awal` | PostgreSQL standby and pg_dump proven |
| honeypot-backup | `honeypot-backup-cowrie-awal` | Cowrie and isolation proven |
| dc-backup | `dc-backup-ad-awal` | soc323.local AD domain and GPO proven |
| wc-backup | `wc-backup-domain-awal` | Domain join, client GPO, and SSH proven |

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

- UC-01 to UC-04 evidence is not produced yet.
- The AbuseIPDB srcip field needs fixing, empty on rule 2502 for example.
- TheHive is still HTTP, HTTPS is not set up.
- Analyst accounts per member are not created yet.
- The OPNsense firmware update is not done yet.
- Backup lab IaC is not created yet.
- SIAP, logbook, and backlog are not updated yet.
