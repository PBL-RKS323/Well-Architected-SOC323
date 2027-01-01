# Kebutuhan Field Backend untuk Desain RKSWATCH

Dokumen ini mencatat field tambahan opsional yang sudah disiapkan fallback-nya di template utama (`templates/`) agar tampilan RKSWATCH dapat menampilkan fitur lengkap tanpa mengubah logika backend saat integrasi frontend ini dilakukan.

Selama field di bawah belum disediakan oleh model atau controller, template tetap berjalan aman menggunakan blok kondisional Jinja (`is defined`).

## 1. Model `Produk` (`models/produk.py`)

| Field / Properti | Tipe yang diharapkan | Lokasi pemakaian | Fallback saat ini |
| --- | --- | --- | --- |
| `swatches` | `list[dict]` berisi `{"name": str, "hex": str, "image": str (opsional), "gallery": list[dict] (opsional)}` | `templates/_produk.html`, `templates/toko/detail.html` | Bagian pilihan warna disembunyikan jika kosong atau belum didefinisikan. |
| `gallery` | `list[str]` atau `list[dict]` (`{"src": path_relatif_static, "label": str}`) | `templates/toko/detail.html` | Menampilkan satu gambar utama dari `static/uploads/<produk.gambar>`. |
| `highlights` | `list[str]` (poin fitur unggulan singkat) | `templates/toko/detail.html` (tab Deskripsi) | Bagian fitur unggulan disembunyikan jika kosong atau belum didefinisikan. |
| `sizes` | `list[str]` (opsi ukuran strap/case bila produk memiliki varian ukuran) | Disiapkan untuk pengembangan lanjutan halaman detail produk | Belum dirender sampai data varian ukuran tersedia di database. |

### Catatan Galeri Multi-Angle

- Aset gambar sudut pandang (multi-angle) RKSWATCH sudah tersedia di `static/images/rkswatch/` (subdirektori `smartwatch-harian/`, `smartwatch-premium/`, `smartwatch-olahraga/`, dan `smartband/`).
- Jika controller mengirim `produk.gallery` dengan lebih dari satu item, `templates/toko/detail.html` otomatis mengaktifkan tombol geser kiri/kanan, penghitung posisi (`1 / N`), baris thumbnail, dan memuat `static/js/rkswatch-gallery.js`.
- Pastikan nilai `src` pada `produk.gallery` adalah path relatif terhadap `static/` (misalnya `images/rkswatch/smartwatch-harian/.../angle-right.jpg` atau `uploads/<nama_file>`).

## 2. Data Tambahan Halaman Beranda (`controllers/toko_controller.py`)

| Variabel Konteks | Tipe yang diharapkan | Lokasi pemakaian | Fallback saat ini |
| --- | --- | --- | --- |
| `faq_list` | `list[dict]` (`{"pertanyaan": str, "jawaban": str}`) | `templates/toko/beranda.html` | Menampilkan 4 pertanyaan umum statis yang selaras dengan alur pembayaran, pengiriman, garansi, dan pelacakan pesanan aplikasi saat ini. |
| `kategori_meta` | `dict` atau objek kategori dengan `gambar` dan `deskripsi_singkat` | `templates/toko/beranda.html` | Menampilkan kartu kategori berbasis ikon dari `IKON_KATEGORI` di `templates/_produk.html`. |

## 3. Data Tambahan Panel Admin (`controllers/admin_controller.py`)

| Variabel Konteks | Tipe yang diharapkan | Lokasi pemakaian | Fallback saat ini |
| --- | --- | --- | --- |
| `products_count` | `int` (total produk aktif) | `templates/layouts/admin.html` | Badge jumlah produk di sidebar admin belum ditampilkan bila variabel tidak dikirim context processor. |

## 4. Sinkronisasi Katalog dan Dokumen Terkait

- Jika tim backend berencana mengganti produk seed demo ke lini jam tangan pintar RKSWATCH, sesuaikan `seed-katalog` dan migrasi/kategori (`Smartwatch Harian`, `Smartwatch Premium`, `Smartwatch Olahraga`, `Smartband`) lalu arahkan gambar produk ke aset yang ada di `static/images/rkswatch/`.
- Catatan konfigurasi non-frontend: `.github/CODEOWNERS` masih memiliki entri `/frontend/` yang dapat diperbarui pada PR terpisah oleh maintainer repository setelah penghapusan folder prototipe lama `frontend/`.
