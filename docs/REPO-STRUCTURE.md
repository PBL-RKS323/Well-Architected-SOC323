# SOC 323 Repository Structure

This repository holds all PBL work: web, infrastructure, configuration, documents, evidence, and reports. One topic per PR to `development`.

```text
web/        application monitored by the SOC
infra/iac/  Wazuh rules, templates, playbooks
config/     sample configuration without secrets
docs/       documents and context
scripts/    operational scripts
evidence/   UC-01 to UC-04 test evidence
reports/    checklists and reports
tests/      application tests
.github/    CI and templates
```

## Move status

| Now | Target | Status |
|---|---|---|
| Application at root | `web/` | Not moved. It touches imports, Docker, and CI. Separate PR. |
| `infrastructure/wazuh_ecommerce_rules.xml` | `infra/iac/wazuh/` | Moved. |
| `infrastructure/README.md` | `infra/README.md` | New index created. Old file stays until references are gone. |
| `deploy/` | `config/` or `infra/iac/` | Not moved. Documents still reference it. |
| `.env.example` | `config/` | Not moved. README and Docker still reference it. |
| `ceklisttugas.md` | `reports/` | Moved. |
| Evidence in documents | `evidence/` | Folder ready. Contents come from real test results. |

## Rules

1. Move a file and update its references in the same PR.
2. Do not delete a file without proof it is a duplicate.
3. No secrets in the repository. Sample configuration uses dummy values.
4. Moving the web application needs a full test run before merge.
5. Evidence must be real. A plan is not evidence.

Versi bahasa Indonesia: [STRUKTUR-REPO.md](STRUKTUR-REPO.md)
