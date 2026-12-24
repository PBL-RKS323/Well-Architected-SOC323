# Backup lab UC evidence, 24 December 2026

This document covers the backup lab only. The main lab is separate and
is not proven by these results. All times are WIB (UTC+7).

## Definitions used

The revised RPP dated 20 December 2026, section 3.3, prioritises four
use cases:

- UC-01 SQL Injection. Nginx web target in Z01-DMZ, `access.log`,
  external attacker test, High severity.
- UC-02 Brute Force. Linux SSH and Windows RDP targets, `auth.log` and
  Event ID 4625, Hydra test, High severity.
- UC-03 Malware Indicator. Endpoint target, Wazuh FIM and Sysmon logs,
  EICAR test file, Critical severity.
- UC-04 Port Scanning. Network reconnaissance, Suricata and firewall
  logs, Nmap test against Z01-DMZ, Medium severity.

Source difference: `docs/tracker/tracker.md` and
`docs/mata-kuliah/soc-essential.md` use the older numbering UC-01 brute
force, UC-02 SQL injection, UC-03 port scanning, UC-04 privilege
escalation. This document uses the revised RPP numbering.

## Test conditions

All 11 Tailscale backup lab VMs were alive on the morning of
24 December 2026. Main lab r1, s1, s2, and DC did not answer, so the
tests ran in the backup lab. Attacker-backup is outside Tailscale and
cannot be triggered from here, so other backup lab VMs sent the test
traffic inside our own lab. The Cloudflare path, sqlmap, Hydra, and
Nmap from an external attacker are not proven.

Wazuh alert, Shuffle execution, and TheHive alert verification was
blocked by an additional Tailscale SSH check for s1-backup and
s2-backup. The status below separates proven triggers and local logs
from central alerts that are not yet verified.

## UC-01 SQL Injection

- Goal: SQL injection payloads recorded in the web-backup Nginx access
  log.
- Steps: 09:16:23 to 09:16:27, linux-client-backup sent four GET
  requests with `OR '1'='1`, `UNION SELECT`, `admin'--`, and `OR 1=1--`
  patterns to web-backup.
- Result: four `access.log` lines recorded, source 100.125.84.56,
  status 404. Example: `GET /produk?id=1 UNION SELECT username,password
  FROM users` at 09:16:24.
- Status: trigger and local log proven. Wazuh alert not yet verified.
  Not a full pass.

## UC-02 Brute Force

- Goal: repeated SSH login attempts recorded in `auth.log`.
- Steps: 09:16:51 to 09:17:00 and 09:17:40 to 09:17:51,
  db-primary-backup attempted SSH as invalid user `soc-uc02-test`
  against web-backup, 18 attempts in total.
- Result: `auth.log` recorded repeated `Invalid user soc-uc02-test from
  100.66.139.100` entries starting 09:16:56.
- Alert chain: Yudha's SOC 323 Telegram group screenshot shows a Wazuh
  level 10 alert, rule 5712 `sshd: brute force trying to get access to
  the system. Non existent user.`, agent web-backup at 09:17, with an
  AbuseIPDB follow-up skipping private/Tailscale IP `100.66.139.100`.
  The srcip field is filled, not empty as with rule 2502 yesterday.
- Status: trigger, local log, Wazuh alert, and Telegram notification
  proven. Shuffle execution and TheHive alert are not yet verified from
  logs because SSH to s1-backup is blocked by the Tailscale check.

## UC-03 EICAR Malware Indicator

- Goal: EICAR test file detected on a Windows endpoint.
- Steps: 09:18:08, the standard EICAR test file was written to
  `C:\Users\Public\eicar-test.com` on wc-backup.
- Result: Microsoft Defender detected `Virus:DOS/EICAR_Test_File` at
  09:18:09, Event ID 1116, Severe severity. The file was gone when
  rechecked at 09:25:47, quarantined or removed by Defender.
- Status: endpoint detection proven. Wazuh alert not yet verified, and
  this test does not prove FIM or Sysmon. Not a full pass.

## UC-04 Port Scanning

- Goal: port scan recorded by Suricata or the firewall.
- Steps: 09:20:17 to 09:21:18, linux-client-backup scanned ports 1 to
  200 on 192.168.10.1 and 192.168.10.11. At 09:23:26 to 09:23:46 the
  same scan ran against the r1-backup WAN address 192.168.104.132. The
  scanner found no open ports.
- Result: the Suricata `eve.json` on r1-backup held no record from the
  scanner address, but the OPNsense filter log recorded 202 block lines
  from 192.168.104.136 to 192.168.104.132, including port 200 at
  09:23:47 WIB on interface em0.
- Alert chain: Yudha's SOC 323 Telegram group screenshot shows a Wazuh
  level 10 alert, rule 87702 `Multiple pfSense firewall blocks`, agent
  s1-backup at 09:23, with an AbuseIPDB follow-up skipping private IP
  `192.168.104.136`. The srcip field is filled.
- Status: firewall detection, Wazuh alert, and Telegram notification
  proven. Suricata detection for this test is not proven, and Shuffle
  execution and TheHive alert are not yet verified from logs.

## Checklist

- [x] UC definitions read from the revised RPP, numbering difference
  recorded.
- [x] UC-01 trigger and Nginx log.
- [x] UC-02 trigger and auth log.
- [x] UC-03 EICAR detection on the endpoint.
- [x] UC-04 firewall detection, Wazuh alert, Telegram notification.
- [ ] Wazuh alert per UC verified on s1-backup.
- [ ] Shuffle execution, TheHive alert, Telegram notification per UC.
- [x] AbuseIPDB srcip filled on UC-02 and UC-04 alerts, private IPs skipped.
- [ ] AbuseIPDB srcip fix for rule 2502 if it is still empty.
- [ ] Attacker-backup test with Nmap and Hydra.

## Next steps

1. Yudha approves the Tailscale SSH check, then the Wazuh, Shuffle, and
   TheHive records for the 09:16 to 09:23 triggers are verified.
2. Fix the AbuseIPDB srcip extraction on s1-backup and verify it with
   one test alert.
3. Repeat UC-04 from attacker-backup or a path that actually crosses a
   Suricata interface.
