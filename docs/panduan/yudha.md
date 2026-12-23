# Panduan Yudha

## Peran
Ketua tim. Pegang desain zona, Wazuh dan Shuffle di s1 Z03-SOC, integrasi alert, repo, laporan, dan koordinasi milestone.

## VM dan zona
s1 di Z03-SOC 192.168.30.10. OPNsense r1 gateway semua zona.

## Langkah kerja
1. Pastikan OPNsense hidup sebelum uji antar zona.
2. Cek Wazuh manager, indexer, dashboard, Filebeat aktif.
3. Cek agent tiap VM Active, bersihkan agent duplikat.
4. Uji alert Wazuh ke Shuffle ke Telegram.
5. Kumpulkan bukti UC-01 sampai UC-04, update SIAP sesuai bukti.

## Verifikasi
Dashboard Wazuh terbuka, agent Active, alert uji sampai Telegram, bukti tersimpan di repo.

## Belum terbukti
Alert ujung ke ujung dan bukti UC belum lengkap. Jangan klaim selesai dulu.
