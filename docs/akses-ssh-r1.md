# Akses SSH r1 dengan kunci Ed25519

[English version](ssh-access-r1.md)

Tanggal: 17 Desember 2026.

Public key SSH Ed25519 milik Connor terdaftar di r1 (OPNsense).
Connor sekarang bisa masuk lewat SSH tanpa password.

## Cara kerjanya

Ini kriptografi asimetris. Ada dua kunci yang berpasangan:

- Public key disimpan di r1, di file `authorized_keys`.
- Private key tetap di mesin Connor. Tidak dibagikan ke siapa pun.

Saat Connor masuk, r1 memberi tantangan.
Connor menandatanganinya dengan private key.
r1 memeriksa tanda tangan itu dengan public key.
Kalau cocok, akses dibuka. Password tidak perlu diketik dan tidak dikirim.

Public key aman dibagikan. Private key dan password tidak pernah ditulis di repo ini.

## Hasil cek r1

Cek read-only pada 17 Desember 2026:

- r1 sehat, OPNsense berjalan normal.
- Tujuh gateway zona subnet hidup: Z01-DMZ, Z02-Client, Z03-SOC, Z04-Analyst, Z05-DC, Z06-DB-Primary, Z07-DB-Backup.
- Firewall aktif.

Tidak ada konfigurasi yang diubah saat cek ini.
