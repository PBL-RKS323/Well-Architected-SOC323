# SOC 323 IaC

Started 18 December 2026 12:24 WIB as logbook and backlog material.
This freezes configuration already proven in the lab so it can be
applied again. No secrets: passwords, tokens, and private keys never
enter the repo. Secret values come from the team password manager or
Ansible Vault on the operator machine.

Indonesian version: [README.md](README.md)

## Contents

| Part | File | Target |
|---|---|---|
| OPNsense zones | `scripts/opnsense-verify.sh` | r1, Z01 to Z07 |
| Wazuh and Shuffle | `playbooks/s1-wazuh-shuffle.yml` | s1, Z03-SOC |
| MISP and TheHive | `playbooks/s2-misp-thehive.yml` | s2, Z04-Analyst |
| DC GPO and audit | `scripts/windows-dc-audit-gpo.ps1` | WS1-DC, Z05-DC |
| Client agent and SSH | `scripts/windows-client-wazuh-ssh.ps1` | SOC-CLIENT-01, Z02-Client |
| Example variables | `group_vars/all.example.yml`, `inventory.example.ini` | all |

The zones are subnet zones, not VLANs: there is no switch, trunk, or
802.1Q tag. Zone names are used as-is in every file.

## Setup

1. Copy `inventory.example.ini` to `inventory.ini` and fill in each
   host management address. The copy is not committed.
2. Copy `group_vars/all.example.yml` to `group_vars/all.yml` and adjust
   the variables. A public SSH key may be filled in, a private key may not.
3. Prove key-only SSH login to each host before applying. Never disable
   the access in use before a new session is proven.

## Apply

Check first, changing nothing:

```bash
ansible-playbook -i inventory.ini site.yml --check --diff
sh scripts/opnsense-verify.sh
```

Apply per part, one host at a time:

```bash
ansible-playbook -i inventory.ini playbooks/s1-wazuh-shuffle.yml
ansible-playbook -i inventory.ini playbooks/s2-misp-thehive.yml
```

Windows, from an administrator PowerShell on the host, `-WhatIf` to check:

```powershell
.\scripts\windows-dc-audit-gpo.ps1 -WhatIf
.\scripts\windows-dc-audit-gpo.ps1
.\scripts\windows-client-wazuh-ssh.ps1 -WhatIf
.\scripts\windows-client-wazuh-ssh.ps1
```

OPNsense is verify-only by default. Renaming interfaces from the old
VLAN labels to zone names happens only with `APPLY=1`, and the script
backs up `config.xml` first:

```bash
APPLY=1 sh scripts/opnsense-verify.sh
```

## Verify

- OPNsense: seven zone gateways up, HTTPS GUI, key-only SSH, Suricata
  running on every zone interface.
- s1: `wazuh-manager`, `wazuh-indexer`, `wazuh-dashboard`, and Filebeat
  active, Shuffle HTTPS, DC and client agents connected.
- s2: MISP and TheHive containers healthy, HTTPS answering, UFW active,
  daily backup scheduled.
- DC: SOC323-Baseline GPO linked and applied, Logon, Process Creation,
  and Account Lockout auditing on.
- Client: domain and local console login proven, Wazuh agent Running,
  key-only SSH, ENG US keyboard. A new snapshot only after login proof.

## Honest limits

- This is the first instalment, not complete IaC. Initial installation
  of Wazuh, MISP, TheHive, and the domain stays manual; what is frozen
  here is the hardening and configuration after that.
- OPNsense firmware and Windows updates are not automated. A Windows
  client update broke boot on 17 December 2026, so updates happen only
  after a snapshot.
- The MISP address in TheHive admin and the Shuffle workflows to
  TheHive and Telegram still need end-to-end testing.
