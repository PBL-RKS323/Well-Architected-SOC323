# SOC 323 Lab Topology

[Bahasa Indonesia](topologi.md)

The lab network has seven subnet zones. OPNsense routes and filters traffic between zones. This is virtual subnet segmentation, not physical VLANs.

| Zone | Subnet | Contents |
|---|---|---|
| Z01-DMZ | 192.168.10.0/27 | Web server, Bastion, honeypot (planned) |
| Z02-Client | 192.168.20.0/25 | Windows client, Ubuntu client |
| Z03-SOC | 192.168.30.0/26 | Wazuh, Shuffle |
| Z04-Analyst | 192.168.40.0/28 | MISP, TheHive |
| Z05-DC | 192.168.50.0/27 | Domain controller |
| Z06-DB-Primary | 192.168.60.0/28 | Primary database |
| Z07-DB-Backup | 192.168.70.0/28 | Backup database |

Each zone gateway is the .1 address on OPNsense.

## Honeypot

The honeypot is planned for Z01-DMZ at 192.168.10.12, running Debian netinst. It is not installed yet, so it is not running.

Its job is to detect scanning and login attempts in the DMZ. Logs will go to Wazuh in Z03-SOC.

Planned firewall rules:

- The honeypot cannot open connections to internal zones.
- Only log traffic to Wazuh may leave the honeypot.
- Admin access to the honeypot goes through the Bastion only.

## Diagram

```mermaid
flowchart TB
    NET[Internet / attacker] --> OPN[OPNsense]
    OPN --> Z01[Z01-DMZ<br/>web, Bastion<br/>honeypot 192.168.10.12 planned]
    OPN --> Z02[Z02-Client]
    OPN --> Z03[Z03-SOC<br/>Wazuh, Shuffle]
    OPN --> Z04[Z04-Analyst<br/>MISP, TheHive]
    OPN --> Z05[Z05-DC]
    OPN --> Z06[Z06-DB-Primary]
    OPN --> Z07[Z07-DB-Backup]
    Z01 -. honeypot logs .-> Z03
```
