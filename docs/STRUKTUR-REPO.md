# Struktur Repo SOC 323

Repo ini berisi semua pekerjaan PBL: web, infrastruktur, konfigurasi, dokumen, bukti, dan laporan. Satu tema satu PR ke `development`.

```text
web/        aplikasi yang dipantau SOC
infra/iac/  rule Wazuh, template, playbook
config/     contoh konfigurasi tanpa secret
docs/       dokumen dan konteks
scripts/    skrip operasional
evidence/   bukti uji UC-01 sampai UC-04
reports/    ceklis dan laporan
tests/      test aplikasi
.github/    CI dan template
```

## Status pindah

| Sekarang | Tujuan | Status |
|---|---|---|
| Aplikasi di root | `web/` | Belum. Menyentuh impor, Docker, dan CI. PR tersendiri. |
| `infrastructure/wazuh_ecommerce_rules.xml` | `infra/iac/wazuh/` | Sudah dipindah. |
| `infrastructure/README.md` | `infra/README.md` | Indeks baru dibuat. File lama tetap sampai referensinya habis. |
| `deploy/` | `config/` atau `infra/iac/` | Belum. Masih dirujuk dokumen. |
| `.env.example` | `config/` | Belum. Masih dirujuk README dan Docker. |
| `ceklisttugas.md` | `reports/` | Sudah dipindah. |
| Bukti di dokumen | `evidence/` | Folder siap. Isi menyusul dari hasil uji nyata. |

## Aturan

1. Pindah file dan perbarui referensinya di PR yang sama.
2. Jangan hapus file tanpa bukti duplikat.
3. Secret tidak masuk repo. Contoh konfigurasi memakai nilai dummy.
4. Pindah aplikasi web perlu test penuh sebelum merge.
5. Bukti harus hasil nyata. Rencana bukan bukti.

English version: [REPO-STRUCTURE.md](REPO-STRUCTURE.md)
