# SSH access to r1 with an Ed25519 key

[Versi Bahasa Indonesia](akses-ssh-r1.md)

Date: 17 December 2026.

Connor's SSH Ed25519 public key is registered on r1 (OPNsense).
Connor can now log in over SSH without a password.

## How it works

This is asymmetric cryptography. There are two paired keys:

- The public key is stored on r1, in the `authorized_keys` file.
- The private key stays on Connor's machine. It is not shared with anyone.

When Connor connects, r1 sends a challenge.
Connor signs it with the private key.
r1 checks the signature with the public key.
If it matches, access is granted. No password is typed or sent.

A public key is safe to share. Private keys and passwords are never written in this repo.

## r1 check result

Read-only check on 17 December 2026:

- r1 is healthy, OPNsense is running normally.
- All seven subnet zone gateways are up: Z01-DMZ, Z02-Client, Z03-SOC, Z04-Analyst, Z05-DC, Z06-DB-Primary, Z07-DB-Backup.
- The firewall is active.

No configuration was changed during this check.
