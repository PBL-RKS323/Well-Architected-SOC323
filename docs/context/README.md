# Indeks Konteks PBL Well Architected SOC 323

Folder ini berisi dokumen konteks proyek. Mulai dari README ini, lalu baca file sesuai urutan atau kebutuhan topik.

## Urutan baca

| Urutan | File | Isi | Sumber | Tanggal/status | Kapan dipakai |
|---:|---|---|---|---|---|
| 1 | [`01-context-umum.md`](01-context-umum.md) | Konteks umum PBL, arsitektur, inventaris VM, use case, risiko, dan pertanyaan terbuka. | Blueprint umum yang diberikan Yudha. | 10 Desember 2026, konteks umum proyek. | Saat membutuhkan gambaran menyeluruh proyek sebelum masuk ke topik khusus. |
| 2 | [`02-context-rpp.md`](02-context-rpp.md) | Transkripsi terstruktur RPP Well Architected SOC 323. | RPP proyek. | Dokumen rencana, bukan bukti implementasi atau pengujian selesai. | Saat memeriksa rencana, ruang lingkup, jadwal, peran, dan target resmi proyek. |
| 3 | [`03-context-implementasi-mata-kuliah.md`](03-context-implementasi-mata-kuliah.md) | Implementasi PBL per mata kuliah, status assignment dan quiz, materi, serta keterbatasan audit. | Audit Learning hanya dibaca. | 10 Desember 2026, termasuk status baca materi dan item belum terverifikasi. | Saat memetakan pekerjaan PBL ke mata kuliah dan memeriksa requirement akademik. |
| 4 | [`04-context-opnsense.md`](04-context-opnsense.md) | Konfigurasi OPNsense terbaru. | Audit OPNsense hanya dibaca. | 10 Desember 2026, 1.336 file konfigurasi. | Saat memeriksa jaringan, firewall, DHCP, DNS, VPN, dan plugin OPNsense. |
| 5 | [`05-context-domain-controller.md`](05-context-domain-controller.md) | Domain Controller, jaringan DC, riwayat perbaikan AD, risiko utilman, dan langkah join domain. | Konteks DC yang diberikan Yudha, password disanitasi. | 11 Desember 2026, belum diverifikasi langsung ke VM. | Saat memeriksa AD DS, DNS domain, join client, NTP, dan migrasi hub-and-spoke. |

## Istilah zona subnet

Segmentasi lab disebut zona subnet, bukan VLAN, karena tidak ada switch, trunk, atau tag 802.1Q. Nama resmi Z01-DMZ sampai Z07-DB-Backup ada di [`../zona-subnet.md`](../zona-subnet.md). Istilah VLAN pada transkripsi RPP (`02-context-rpp.md`), materi mata kuliah (`03-context-implementasi-mata-kuliah.md`), dan nama menu OPNsense (`04-context-opnsense.md`) dipertahankan karena itu sumber historis dan nama fitur, bukan nama zona lab.

## Aturan pengelolaan

- Satu topik satu file.
- Nama file memakai huruf lowercase, nomor urut, dan tanda hubung.
- Jangan membuat file bernama `CONTEXT.md` lagi di folder ini.
- Perbarui file yang sama bila topiknya sama, jangan membuat duplikat dengan nama baru.
- Jangan memasukkan password, token, atau private key ke folder ini.
- Jika ada perbedaan antarfile, periksa tanggal, sumber, dan status verifikasinya sebelum menjadikannya dasar keputusan.
