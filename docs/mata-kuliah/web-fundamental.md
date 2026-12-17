# Web Fundamental (RKS304)

## Materi inti

HTML, CSS, JavaScript, dan cara aplikasi web bekerja: frontend, backend, database, dan API.

## Diterapkan di PBL

- Aplikasi web target berjalan sebagai layanan di zona DMZ. Inilah aplikasi yang jadi sasaran uji serangan di skenario SOC.
- Repo berisi aplikasi Flask lengkap: frontend, template, file statis, backend, dan tes.
- Dokumentasi API dan ERD backend ada di folder docs.
- Aplikasi bisa dijalankan dengan Docker.

## Belum diterapkan

- Aplikasi web belum dipindah ke folder web di struktur repo baru, karena menyentuh impor Python, Dockerfile, dan CI. Itu pekerjaan tersendiri.
- Web server DMZ di host Intan belum terbukti selesai pada audit terakhir.
- Hasil uji keamanan aplikasi, contoh SQL injection, belum tersimpan sebagai bukti.

## Langkah berikut

Selesaikan web server DMZ, jalankan uji UC-02 SQL injection, dan simpan buktinya. Pindah folder aplikasi dilakukan dengan tes penuh.
