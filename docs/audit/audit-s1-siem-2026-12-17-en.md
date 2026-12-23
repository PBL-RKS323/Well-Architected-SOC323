# s1 SIEM Audit and Fixes, 17 December 2026

Host `soc`, Ubuntu 26.04.1 LTS, zone Z03-SOC `192.168.30.10/26`, Tailscale `100.99.37.48`.

Wazuh manager, indexer, dashboard 4.14.9-1 and Filebeat are active. Dashboard HTTPS works, indexer is localhost only. Shuffle runs in Docker. Six agents are registered, only the DC was connected. Wazuh to Shuffle integration exists at level 10 JSON.

High findings fixed: UFW was off and ports were reachable through the NAT adapter, Shuffle `.env` was world readable, SSH password and X11 were on, no scheduled backup, stale Shuffle base URL. Fixes verified: backup first, `.env` 600, Shuffle HTTPS bound to zone and Tailscale only with other ports on localhost, SSH key-only for user s1, UFW default deny with zone and tailnet rules, daily backup at 02:30 tested. Wazuh, dashboard, Shuffle and the DC agent stayed up.

Open: 23 package updates, unpinned Shuffle `latest` images, client and s2 agents not connected, duplicate agent names, backup on one disk, end to end TheHive and Telegram workflow test.
