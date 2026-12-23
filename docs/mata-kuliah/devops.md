# DevOps (RKS305)

Dosen: Antoni Haikal.

## Materi inti

Version control dengan Git, branch dan pull request, CI untuk tes otomatis, container dengan Docker, dan deployment yang bisa diulang.

## Diterapkan di PBL

- Repo proyek memakai branch main dan development dengan branch protection. Perubahan masuk lewat pull request.
- CI berjalan di repo untuk tes aplikasi web.
- Aplikasi web punya Dockerfile dan docker-compose, jadi bisa dijalankan ulang di mesin lain.
- Struktur folder repo dirapikan per tema: web, infra, config, docs, scripts, evidence, reports. Usulannya ada di PR terbuka.
- Konfigurasi yang bisa disimpan sebagai file mulai dikumpulkan, contoh rule Wazuh di folder infra.

## Belum diterapkan

- CD otomatis ke server belum ada. Deployment masih manual.
- IaC untuk VM dan OPNsense belum ada. Ekspor konfigurasi OPNsense yang aman belum disimpan di repo.
- Workflow Shuffle dan template MISP atau TheHive belum disimpan sebagai file.

## Langkah berikut

Simpan konfigurasi penting sebagai file di repo, lalu buat release per milestone sebagai penanda versi laporan.
