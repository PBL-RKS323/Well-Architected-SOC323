# OPNsense Audit and Fixes, 17 December 2026

[Versi Indonesia](audit-perbaikan-opnsense-2026-12-17.md)

OPNsense r1 is the gateway for seven subnet zones, Z01-DMZ to Z07-DB-Backup. The audit covered the GUI and CLI, read-only first, then one fix at a time with a config backup and verification after each step.

## Initial findings

- The GUI was HTTP and listening on all interfaces.
- Root SSH still accepted passwords, listening on all interfaces.
- Six vulnerable packages: unbound, python313, krb5, zstd, sqlite3, strongswan.
- The Client to DC rule allowed all ports, shadowing the specific AD rule below it.
- The Tailscale to DC zone rule allowed all ports for the whole tailnet.
- Each zone web rule allowed port 80/443 to any destination, including other zones and the firewall.
- Suricata only monitored WAN, DMZ, Client, and Tailscale. Rules were last updated 8 November 2026 and the update cron was off.
- Interface names still said VLAN 10 to 70, although these are subnet zones, not 802.1Q VLANs.

## Fixes

1. Interface names changed to Z01-DMZ, Z02-Client, Z03-SOC, Z04-Analyst, Z05-DC, Z06-DB-Primary, Z07-DB-Backup. Subnets, rules, and NAT unchanged. All seven gateways verified up.
2. The GUI is now HTTPS only with the existing certificate, listening only on Z07-DB-Backup, Tailscale, and localhost. The HTTP listener is off.
3. SSH is now key-only. PasswordAuthentication off, PubkeyAuthentication on, listening only on Z07-DB-Backup, Tailscale, and localhost. Connor's Ed25519 public key is registered, the private key is never shared.
4. The Client to DC all-ports rule is disabled. Only Active Directory ports to HOST_DC remain: 53, 88, 123, 135, 137-139, 389, 445, 464, 636, 3268, 3269, 49152-65535.
5. The Tailscale to DC zone all-ports rule is disabled. Only Active Directory ports to HOST_DC remain.
6. Zone and Tailscale web rules now only reach public destinations. The PRIVATE_NETS alias holds 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16, 100.64.0.0/10 and the rules invert it, so web traffic between zones and to the firewall no longer passes through these rules. Specific internal rules such as Wazuh and MISP/TheHive stay up.
7. Suricata monitors all zone interfaces, WAN, and Tailscale. The daily rule update cron at 00.00 UTC is enabled. Rules updated 17 December 2026.
8. Firmware: the full 26.7.11p2 package update is available, 117 packages. Mirror downloads are very slow and the openssl35 fetch failed twice, so the six vulnerable packages are not yet updated as of this writing. A targeted 18-package upgrade was attempted, the other packages are cached, only openssl35 remains. Schedule the update when the network is stable, then verify a clean pkg audit.

## The permitrootlogin incident

While disabling SSH passwords, the permitrootlogin option was removed as well. In OPNsense that option is overall root login permission, not just password login. Root SSH was locked out, including public key. The GUI and console stayed intact. Recovery was done in the GUI: Root Login re-enabled, Password Authentication left off. The correct configuration is permitrootlogin on and passwordauth off, so root can only log in with a public key. After recovery, key-only SSH was verified from a new session.

Lesson: change one option, verify from a new session, do not close the old session before the new one is proven. The pre-hardening config backup is stored on r1.

## Logbook material

17 December 2026: OPNsense GUI and CLI audit, interface rename to subnet zones, HTTPS-only GUI, Ed25519 key-only SSH, narrowed Client to DC, Tailscale to DC, and inter-zone web rules, Suricata on all interfaces plus rule update cron, vulnerable package update. The permitrootlogin incident and its recovery are recorded as they happened.

## Remaining risk

- OpenVPN still runs beside Tailscale. Pick one path or keep both with a clear reason.
- The DMZ bastion can still reach the DC, DB primary, and DB backup zones on all ports.
- The Pasha OpenVPN user still has all ports to the DC and Client zones.
- Suricata is IDS pcap mode, not inline IPS. Detection only, no blocking.
- The WAN port forward to the DMZ web server is active, the DMZ host is not yet verified up.

## Firmware mirror update, evening of 17 December 2026

The default mirror pkg.opnsense.org timed out from r1. Fourteen official mirrors from the OPNsense firmware list were tested from r1 with the same packagesite file. Fastest was ServerBase Zurich, mirror-opnsense.serverbase.ch, 308,603 bytes in 2.07 seconds. The mirror was switched to ServerBase, a config backup was saved on r1 first, the pkg repository was verified pointing at the new mirror, and the 922-package catalogue downloaded cleanly.

The 26.7.11p2 update was run through the official firmware launcher, 105 packages to upgrade, 192 MiB to download. The first fetch failed on the icu package, pkg timeout was raised to 120 seconds with 5 retries, the update was rerun and icu passed. During the second fetch, r1 went offline from Tailscale at 21:58 WIB and had not returned by 22:14 WIB, while other peers on the same tailnet stayed reachable. The update is therefore not finished and pkg audit cannot yet be verified clean. Downloaded packages remain in the r1 cache, so the update only needs resuming once r1 is back, then version, pkg audit, and services must be verified.
