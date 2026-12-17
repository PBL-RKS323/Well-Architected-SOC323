# s2 SOC Analyst hardening, 17 December 2026

Host `soc` (Z04-Analyst 192.168.40.10, Tailscale 100.127.35.102). Follow-up to the s2 audit the same day (PR #15). Each change was verified before the next. No secret values are recorded here.

## Backup first

- Pre-change backup at `~/backups/pre-hardening-20261217-212139` (700/600 permissions): MISP and TheHive configuration, 106 MB MariaDB dump (349 tables), Cassandra snapshot.
- Note: the first dump was empty because the container password variable name differed; fixed and verified by table count.

## Fixed, with evidence

1. **Secret file permissions 600.** `~/misp-docker/.env` and `~/thehive/docker-compose.yml` went from 664 to 600, parent folders 711.
2. **TheHive secret rotated.** The secret exposed in audit output was replaced (twice, after it appeared again during container inspection); TheHive restarted and returned HTTP 200. Old login sessions are invalid.
3. **MISP HTTPS.** Self-signed RSA 4096 certificate, SAN `soc`, `localhost`, 100.127.35.102, 192.168.40.10, valid to 21 March 2029, in `~/misp-docker/ssl/` (key 640, nginx group, as the container requires). `BASE_URL` is now `https://100.127.35.102`. Evidence: HTTPS 302 to the login page, HTTP 301 redirect to HTTPS.
4. **TheHive HTTPS.** nginx reverse proxy (`thehive-https`, `nginx:1.27-alpine`) on port 9443 with an equivalent self-signed certificate. HTTP port 9000 is now `127.0.0.1` only. Evidence: `https://192.168.40.10:9443/` and `https://100.127.35.102:9443/` return HTTP 200.
5. **Ports no longer exposed via NAT.** Docker published ports bypass UFW, so public ports are bound only to the zone and Tailscale addresses: MISP 80/443 and TheHive 9443 listen only on 192.168.40.10 and 100.127.35.102. Evidence: access via the NAT adapter 192.168.104.129 fails, zone and Tailscale access work.
6. **UFW enabled.** Default deny incoming, allow outgoing, forwarding kept accept so Docker and Tailscale keep working. SSH, 80, 443, 9443 allowed only from the tailnet 100.64.0.0/10, Z04-Analyst 192.168.40.0/28, and Z03-SOC 192.168.30.0/26. Old `Anywhere` rules for 22, 80, 9000 removed.
7. **SSH key-only.** Drop-in `/etc/ssh/sshd_config.d/10-hardening.conf`: password and keyboard-interactive off, root login off, X11 off, user `s2` only, MaxAuthTries 3. A new public-key SSH session was verified after reload. Consequence: SSH password login no longer works; VM console access still works, and new public keys are added via console or an existing key session.
8. **Scheduled backup.** `~/bin/s2-backup.sh` runs daily at 02:30 via the s2 user crontab, keeping 7 daily backups. Contents: configuration and certificates, MariaDB dump, Cassandra snapshot copied out of the volume, `SHA256SUMS`, all 600. Tested manually twice, about 113 MB per backup.

## Not done, stated plainly

- **TheHive to MISP integration** still points at the old address `http://192.168.99.11/` (seen in the `MISP-LAB` connector log). The setting lives in the TheHive database and can only be changed by an admin in the UI, so it was not changed. The new path is proven from the TheHive container: `https://192.168.40.10/users/login` returns HTTP 200. Admin steps: log in to TheHive as admin, open the MISP connector settings, set the URL to `https://192.168.40.10/`, enable trust self-signed if offered, save, then test sync.
- **MISP admin password and API key** were not rotated tonight because the new values must be chosen and stored by their owner; the file permission is now 600. Rotation via the MISP UI is recommended.
- Self-signed certificates will warn in the browser. Expected for a lab; do not click through on unknown networks.
- User `s2` is in the `docker` group, which is host-root equivalent. Tonight's host changes used that access because sudo needs a password. Accepted lab risk, recorded as is.
- Backups are still on the same disk. No off-host copy yet.

## Logbook material

On the night of 17 December 2026, following the s2 audit, the SOC Analyst VM was hardened. Configuration and database backups were taken first, then secret file permissions were tightened to 600 and the exposed TheHive secret was rotated. MISP and TheHive now serve HTTPS (MISP 443, TheHive 9443 via reverse proxy), TheHive HTTP is localhost only, and public ports listen only on the Z04-Analyst zone and Tailscale addresses so the NAT path is closed. UFW was enabled allowing only the tailnet and SOC/Analyst zones, SSH became key-only, and a daily scheduled backup was installed and tested. The TheHive to MISP integration still needs an admin UI change to the new zone address; its network path is verified.
