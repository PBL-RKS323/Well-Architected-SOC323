# SOC Essential (RKS301)

Dosen: Andy Triwinarko dan Hamdani Arif.

## Materi inti

Cara kerja Security Operations Center: mengumpulkan log, SIEM, aturan deteksi, triase alert, SOAR untuk otomasi respons, dan threat intelligence.

## Diterapkan di PBL

- Wazuh berjalan sebagai SIEM di zona SOC, dengan dashboard dan agent di host lab.
- Shuffle disiapkan sebagai SOAR untuk otomasi alert.
- MISP dan TheHive berjalan di zona Analyst untuk threat intelligence dan penanganan kasus.
- Rule deteksi Wazuh mulai disimpan di repo.
- Skenario use case dirancang: UC-01 brute force, UC-02 SQL injection, UC-03 port scanning, UC-04 privilege escalation.

## Belum diterapkan

- Bukti UC-01 sampai UC-04 belum ada. Skenarionya masih rencana, belum ada tangkapan layar atau log hasil uji yang tersimpan.
- Alur Wazuh ke Shuffle ke Telegram belum terbukti ujung ke ujung pada audit terakhir.
- Agent Wazuh di DC dan client belum terbukti aktif pada audit terakhir karena host dan jalur zonanya bermasalah.
- Folder evidence di repo masih kosong.

## Langkah berikut

Jalankan uji UC satu per satu, simpan bukti log dan tangkapan layarnya di folder evidence, dan buktikan alur alert sampai Telegram.
