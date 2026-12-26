# Virtual Network Editor

[English](README.en.md)

File `Virtual_Network_Editor__VMware.bin` adalah ekspor konfigurasi Virtual Network Editor VMware. Isinya tujuh zona subnet Z01-DMZ sampai Z07-DB-Backup.

SHA256: `47c5b982ad22bb32b15ca7f9226d4181c57cd5ce80d6e81ff39ce111a10f1430`

## Import

1. Buka Virtual Network Editor sebagai administrator.
2. Klik Import, pilih file `.bin` ini.
3. Cek nama zona, subnet, dan mask satu per satu.
4. Cek tiap VM tetap nempel VMnet yang benar.
5. Baru klik Apply atau OK.

## Peringatan

Jangan langsung Apply. Mask di file ekspor perlu dicek lawan desain zona, terutama Z03-SOC, Z05-DC, dan Z07-DB-Backup. Import bisa menimpa konfigurasi VMnet yang sudah ada. Ekspor konfigurasi lama dulu sebagai cadangan.
