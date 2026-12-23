# SOC 323 Subnet Zones

This lab uses subnet zones, not VLANs. There is no switch, trunk, or 802.1Q tag. Each zone is its own subnet on OPNsense. OPNsense routes and filters traffic between zones. Without OPNsense, traffic between zones does not pass. Tailscale addresses are a separate VPN path.

Zone names use a sequence code, then the function.

## Official names

| Zone | Contents | Subnet | Gateway |
|---|---|---|---|
| Z01-DMZ | Web server, honeypot | 192.168.10.0/27 | 192.168.10.1 |
| Z02-Client | Windows client, Ubuntu client | 192.168.20.0/25 | 192.168.20.1 |
| Z03-SOC | Wazuh, Shuffle | 192.168.30.0/26 | 192.168.30.1 |
| Z04-Analyst | MISP, TheHive | 192.168.40.0/28 | 192.168.40.1 |
| Z05-DC | Domain controller, DNS | 192.168.50.0/27 | 192.168.50.1 |
| Z06-DB-Primary | Primary database | 192.168.60.0/28 | 192.168.60.1 |
| Z07-DB-Backup | Backup database | 192.168.70.0/28 | 192.168.70.1 |

## Use

- Virtual Network Editor: name each VMnet after its zone. This changes the label only. Subnets and gateways stay the same.
- OPNsense: use the zone name as the interface description.
- Reports: write "subnet zone", not "VLAN".
- KeePass: one entry per zone, with subnet, gateway, interface, VMs, and host. Passwords and tokens stay in KeePass only.

## Old labels

10 is Z01-DMZ, 20 is Z02-Client, 99 is Z03-SOC, 77 is Z04-Analyst, 80 is Z05-DC, 84 is Z06-DB-Primary, 85 is Z07-DB-Backup.

## Open issue

Older context documents still use subnets 99, 77, 80, 84, and 85. The latest lab design uses 30, 40, 50, 60, and 70. The team needs to pick one set, then update the documents, OPNsense rules, and test evidence together.

The word VLAN stays in the RPP, course material, and OPNsense menus. Those are source and feature names, not lab zone names.

Versi bahasa Indonesia: [zona-subnet.md](zona-subnet.md)
