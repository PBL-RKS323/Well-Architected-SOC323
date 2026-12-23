# SOC 323 Team Guide, English Summary

Well Architected SOC 323 is a small security lab. Seven subnet zones, Z01-DMZ to Z07-DB-Backup, connect through OPNsense. This is subnet segmentation, not physical VLAN, because there is no switch or trunk.

Roles: Yudha leads and runs Wazuh and Shuffle on s1. Ihsan runs OPNsense and MISP and TheHive on s2. Pasha runs the Domain Controller and Windows client. Intan runs the DMZ web server and Ubuntu client. Pedro rebuilds the databases and Bastion, with a Debian honeypot planned in the DMZ.

Rule: record proof for every finished step. Unproven work stays marked unproven. Current gaps: DC and client console login, client to DC path, Intan and Pedro hosts, and UC-01 to UC-04 evidence.
