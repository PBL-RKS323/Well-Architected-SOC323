# DC and SOC Client Setup

Date: 18 December 2026, 11:52-12:05 WIB. Logbook and backlog material.

## Proven

- DC WS1-DC, domain ws1.local, key-only SSH as administrator. Client SOC-CLIENT-01 domain-joined, key-only SSH as socadmin, new Tailscale IP 100.119.109.31.
- All GPOs backed up before changes to C:\SOC323-Backup\GPO-20261218-115318 on the DC, with SOC323-Baseline HTML and XML reports.
- SOC323-Baseline is linked to the SOC323 OU and applied on the client. Added: process command-line auditing, LmCompatibilityLevel 5, RestrictAnonymous 1, larger Security and System event logs.
- Audit policy on DC and client: Logon, Process Creation, Account Lockout, User Account Management, Security Group Management, success and failure. DC also Directory Service Changes.
- Keyboard ENG US on both. Adapters renamed to honest zone names Z05-DC and Z02-Client. These are subnet zones, not VLANs.
- Specific zone routes installed through each zone gateway. DC DNS A record cleaned to zone and Tailscale addresses only.
- Wazuh agent 4.14.9 reinstalled on the client as client-vlan20, manager 100.99.37.48:1514 TCP, service running. DC agent dc-vlan50 running.
- analyst1 enabled and not locked out. No password was reset.

## Not yet proven

- s1 and r1 were offline during setup, so Wazuh connection and client-to-DC zone path are not yet proven. Agents retry automatically.
- New GPO registry values reach the client after r1 is back and gpupdate succeeds.
- Detach the Windows and autounattend ISOs in VMware and take fresh snapshots after console login is proven. Host-side steps, not verified over SSH.
