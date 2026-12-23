# MISP audit on s2 — 18 December 2026

Time: 18 December 2026, 14:01–14:12 WIB (UTC+7). Host s2 (Z04-Analyst,
192.168.40.10), SSH key-only access. No secret values in this document.

## Summary

MISP is healthy but still empty as threat intelligence: 0 events,
0 attributes, feeds disabled, no taxonomy or warninglist enabled. One site
admin user, one organisation with the generic name `ADMIN`. Safe fixes that
could be done immediately are done and verified below.

## Verified state

| Item | Result |
|---|---|
| Version | MISP core 3.0.0, PHP 8.4.28, MariaDB 10.11, Valkey 7.2 |
| Containers | core, nginx, db, redis, modules all `healthy`; mail running without healthcheck; guard not running (profile) |
| Images | `latest` for core/nginx/modules, not pinned; `CORE_TAG=v2.5.50` in `.env` is not used by compose (`CORE_RUNNING_TAG` empty) |
| BASE_URL | `https://100.127.35.102` (Tailscale). Zone login `https://192.168.40.10/users/login` returns 200, but the zone root redirects to the Tailscale address |
| Certificate | self-signed, SAN `soc`, `localhost`, Tailscale IP, zone IP, `127.0.0.1`; valid until 21 March 2029 |
| Public ports | 80/443 only on zone and Tailscale IPs; DB, Redis, modules, mail Docker-internal only |
| Workers | default, email, cache, prio, update, scheduler running |
| Modules | enrichment, import, export, action enabled against `misp-modules`; hover disabled |
| Users/orgs | 1 site admin (`ihsan@rks323.local`), 1 local org `ADMIN`, 6 default roles, 1 auth key |
| Data | 0 events, 0 attributes, 0 sightings, 0 sharing groups, 0 sync servers |
| Feeds | 2 default feeds (CIRCL OSINT, Botvrij.eu), both `enabled=0`, caching off |
| References | 185 taxonomies (0 enabled), 232 warninglists (0 enabled), 147 galaxies |
| Jobs | 36 jobs, latest 18 Dec 03:26 UTC, all completed; feed cache/fetch 0 because feeds are off |
| Logs | 646 rows; 130 API-key `auth_fail` on 14–15 Dec, none since; 6 logins |
| Backup | daily cron 02:30, retention 7, single disk. Today's run was missed because the host only came up in the morning |
| Host | Ubuntu 26.04.1, disk 60%, RAM 5.7/7.2 GiB, 67 updatable packages, clock not synchronised (chrony offset to r1 about -393 seconds) |

## Findings

### High

1. `Security.encryption_key` is not valid (configLint: at least 32 chars).
   Sensitive database values, such as remote server keys, are stored
   unencrypted. Needs a new key from the owner, then `cake admin reencrypt`.
2. Database and Redis passwords are too short per `cake admin securityAudit`
   (DB at least 17, Redis at least 32 chars). Rotation needs a maintenance
   window because `.env`, MariaDB, and Redis must change together.
3. MISP is still empty: feeds off, taxonomies/warninglists off, 0 events.
   As threat intelligence it adds no value to the SOC yet.
4. Host clock is not synchronised. MISP, TheHive, and Wazuh log correlation
   can be off by minutes. The r1 NTP source is reachable but not selected.

### Medium

5. BASE_URL points at the Tailscale IP. Zone users and zone integrations
   (for example TheHive) get redirected out of the zone. Needs a hostname
   that resolves the same on zone and Tailscale, or a primary-address decision.
6. `latest` images are not pinned and the `.env` tags do not match what runs.
   The next update can change without a record.
7. One site admin user for everything. No per-analyst users, team org, or
   limited roles yet. Admin TOTP/GPG not verified active.
8. Email: signing and STARTTLS off, smarthost empty. Email notifications
   cannot be relied on yet.
9. PHP session strict mode off, bits per character 4 (recommended at least 5).
   This is a PHP image setting and needs a tested compose override.
10. Single-disk backup, and cron is missed when the host is off at 02:30.
    `SHA256SUMS` covers configs and the MariaDB dump, not the Cassandra tar.

### Low

11. `misp-guard` not running, mail without healthcheck.
12. Docker images 17 GB, 7.5 GB reclaimable; build cache 6.5 GB.
13. 67 host packages updatable.

## Fixes applied 18 December 2026

Backup first: `~/backups/daily-20261218-140252` (109 MB, MariaDB dump
106 MB), `sha256sum -c` OK, `gzip -t` OK.

1. `Security.force_https` set to `true` via `cake admin setSetting`.
   Core restarted and returned `healthy`. Zone and Tailscale login 200.
   Session cookie verified `Secure`, `HttpOnly`, `SameSite=Lax`.
   Note: CLI `securityAudit` still shows the Browser error because the CLI
   context is not HTTPS; the cookie evidence above is what counts.
2. `docker-compose.yml` permission 664 to 644. `.env` and `privkey.pem` stay 600.
3. `privkey.pem` added to the local misp-docker `.gitignore` so the GPG key
   cannot be committed by accident. It was previously untracked.
4. Today's backup run manually and verified, covering the missed cron.

Not changed: passwords, encryption key, feeds, org, users, BASE_URL, clock.
Those need an owner decision or owner-supplied values.

## Next steps

1. Owner sets `Security.encryption_key` (32+ chars), runs
   `cake admin reencrypt`, verifies `configLint` is clean.
2. Rotate DB and Redis passwords in a maintenance window, backup first.
3. Decide the primary MISP hostname for zone and Tailscale, change BASE_URL once.
4. Enable the CIRCL OSINT feed with caching first, measure load, then fetch
   events. Enable only the taxonomies and warninglists the team uses.
5. Create the team org and per-analyst users with limited roles.
6. Fix host clock sync to r1, verify `NTPSynchronized=yes`.
7. Pin core/nginx/modules images to the tag or digest running now.
8. Copy backups off-host; include the Cassandra tar in `SHA256SUMS`.

## Logbook entry

18 December 2026 14:01–14:12 WIB: full MISP audit on s2 over SSH key-only.
Containers healthy, MISP 3.0.0, but data still empty and feeds/references off.
Manual backup verified, `force_https` enabled with Secure cookie proven,
compose permission tightened, `privkey.pem` added to `.gitignore`.
Remaining: encryption key, DB/Redis password rotation, primary hostname,
feed activation, per-analyst users, clock sync, image pinning, off-host backup.
