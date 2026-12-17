# s2 SOC Analyst Audit, 17 December 2026

Read-only SSH audit. No configuration was changed.
Indonesian version: [audit-s2-soc-analyst-2026-12-17.md](audit-s2-soc-analyst-2026-12-17.md)

## Summary

- Host `soc`, Ubuntu 26.04.1 LTS, VMware. Zone Z04-Analyst `192.168.40.10/28`, Tailscale `100.127.35.102`.
- A second NAT adapter `ens34` (`192.168.104.129/24`) is still active, outside the zone design.
- RAM 5.2 GiB, swap 1.4 GiB used. Disk 61% used. Clock not synchronized, chrony NTS timeouts.
- 67 packages upgradable. Login users: `root` and `s2` only.
- Wazuh agent 4.14.1 running, no manager connection on 1514/1515 seen while s1 was offline. Shuffle is not installed on s2.

## Docker services

Nine containers, none privileged. MISP 3.0.0 with MariaDB 10.11 and Valkey 7.2, all healthy. TheHive 5.2.16-1 with Cassandra 4 and Elasticsearch 7.17.9. Databases stay on internal Docker networks. Ports 22, 80, 443, and 9000 listen on all interfaces.

## High findings

1. MISP and TheHive are HTTP only. MISP port 443 serves no certificate.
2. Ports listen on all interfaces including the NAT adapter, and UFW is disabled. Zone segmentation can be bypassed.
3. `~/misp-docker/.env` is mode 664 and holds admin password, encryption key, and salt. Values are not recorded here.
4. TheHive secret is plaintext in `~/thehive/docker-compose.yml`, mode 664. Move it to a 600 env file and rotate it.
5. SSH still allows password login, X11Forwarding is on, one authorized key registered.
6. TheHive to MISP integration is broken. It points to the old address `192.168.99.11` and times out.
7. No scheduled backup for MISP, TheHive, MariaDB, or Cassandra. Data lives only in local Docker volumes.

## Medium findings

- MISP images use the `latest` tag, not pinned.
- Elasticsearch 7.17.9 is from 2023, TheHive image is about 20 months old.
- Elasticsearch security is disabled and Cassandra uses AllowAllAuthenticator. Fine internal, risky if exposed.
- Elasticsearch cluster is yellow with one unassigned shard, expected on single node.
- `misp-guard` is in compose but not running.
- Docker images take about 17 GB, 7.5 GB reclaimable.
- MISP BASE_URL still uses the Tailscale address over HTTP.

## Good points

- Containers restart automatically, none privileged, several run non-root.
- Databases and cache are not exposed to the network.
- MISP private key is mode 600. Core services report healthy.

## Suggested fix order

1. Remove or restrict the NAT adapter, bind ports to Z04 and Tailscale, enable UFW.
2. HTTPS for MISP and TheHive.
3. Tighten secret file permissions to 600, rotate the TheHive secret.
4. SSH key-only, disable password and X11Forwarding.
5. Fix the MISP address in TheHive and test the integration.
6. Scheduled backups stored outside the VM.
7. Pin image versions, plan Elasticsearch and TheHive updates.
8. Fix NTP so the clock syncs for log correlation.
9. Prove the Wazuh agent connects when s1 is up.
