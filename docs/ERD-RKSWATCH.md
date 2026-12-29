# ERD Database RKSWATCH (PBL RKS-304 + SOC 323)

Dokumen ini menjelaskan rancangan database PostgreSQL untuk aplikasi e-commerce
**RKSWATCH** (Flask monolitik) setelah desain frontend 2026 diintegrasikan.
Rancangan memenuhi 13 kebutuhan fungsional OUTPUT PBL #1 RKS-304 dan
kebutuhan field backend di [`FRONTEND-KEBUTUHAN-BACKEND.md`](FRONTEND-KEBUTUHAN-BACKEND.md).

## Prinsip desain

1. **Normalisasi katalog**: kategori, produk, varian warna, ukuran, galeri
   multi-angle, spesifikasi, dan highlight dipisah tabel agar setiap data
   berulang punya satu tempat.
2. **Snapshot transaksi**: item pesanan menyimpan salinan nama, merek, varian,
   dan harga saat checkout supaya riwayat tidak berubah bila katalog diubah.
3. **Integritas & keamanan**: foreign key dengan `ON DELETE CASCADE` untuk data
   anak katalog, `SET NULL` untuk referensi riwayat; harga & stok dihitung
   ulang di server (bukan dari form).
4. **Audit & SOC**: log keamanan tetap ditulis ke `logs/security.log` (format
   Wazuh), bukan ke tabel database.

## Diagram ERD

```mermaid
erDiagram
    users ||--o{ alamat : "punya"
    users ||--o{ keranjang_item : "isi"
    users ||--o{ favorit : "simpan"
    users ||--o{ pesanan : "buat"
    users ||--o{ ulasan : "tulis"
    users ||--o{ kode_otp : "terima"

    kategori ||--o{ produk : "mengelompokkan"
    produk ||--o{ produk_galeri : "punya galeri"
    produk ||--o{ produk_warna : "punya warna"
    produk ||--o{ produk_ukuran : "punya ukuran"
    produk ||--o{ produk_highlight : "punya highlight"
    produk ||--o{ keranjang_item : "ada di"
    produk ||--o{ favorit : "difavoritkan"
    produk ||--o{ ulasan : "diulas"
    produk ||--o{ pesanan_item : "dibeli"

    produk_warna ||--o{ produk_warna_galeri : "galeri per warna"
    produk_warna ||--o{ keranjang_item : "dipilih"
    produk_ukuran ||--o{ keranjang_item : "dipilih"

    keranjang_item }o--|| produk : ""
    pesanan ||--o{ pesanan_item : "berisi"
    pesanan ||--o{ pesanan_riwayat : "riwayat status"
    pesanan ||--o| pembayaran : "bukti bayar"
    kupon ||--o{ pesanan : "dipakai"

    users {
        int id PK
        string username UK
        string email UK
        string nama_lengkap
        string password_hash
        string role "admin | staf | customer"
        boolean aktif
    }
    kategori {
        int id PK
        string nama UK
        string slug UK
        string ikon
        string deskripsi
        string deskripsi_singkat "BARU"
        string gambar "BARU"
        int urutan
        boolean aktif
    }
    produk {
        int id PK
        string nama_produk
        string merek
        string kategori
        int kategori_id FK
        decimal harga
        decimal harga_normal
        int stok
        text deskripsi
        text spesifikasi "Nama: Nilai per baris"
        string garansi
        string gambar "nama file di static/uploads"
        string slug UK "BARU"
        string sku "BARU"
        string badge "BARU"
        string spec_short "BARU"
        boolean is_featured "BARU"
        boolean is_new "BARU"
        int best_seller_rank "BARU"
    }
    produk_galeri {
        int id PK
        int produk_id FK
        string src "path relatif static/"
        string label "Depan, 3/4 Kanan, ..."
        int urutan
    }
    produk_warna {
        int id PK
        int produk_id FK
        string nama
        string kode_warna "hex"
        string gambar "path relatif static/"
        int urutan
    }
    produk_warna_galeri {
        int id PK
        int warna_id FK
        string src
        string label
        int urutan
    }
    produk_ukuran {
        int id PK
        int produk_id FK
        string nama "S | M | L | Standar"
        int urutan
    }
    produk_highlight {
        int id PK
        int produk_id FK
        string teks
        int urutan
    }
    keranjang_item {
        int id PK
        int user_id FK
        int produk_id FK
        int warna_id FK "BARU, opsional"
        int ukuran_id FK "BARU, opsional"
        int jumlah
    }
    favorit {
        int id PK
        int user_id FK
        int produk_id FK
    }
    pesanan {
        int id PK
        string kode UK
        int user_id FK
        string status
        string metode_pengiriman
        string metode_pembayaran
        string nama_penerima
        string telepon
        string alamat
        string kota
        string kode_pos
        decimal diskon
        int kupon_id FK
        decimal subtotal
        decimal ongkir
        decimal total
        datetime batas_bayar
        string bukti_bayar "file di folder privat"
        string nomor_resi
    }
    pesanan_item {
        int id PK
        int pesanan_id FK
        int produk_id FK
        string nama_produk
        string merek
        string warna "BARU, snapshot"
        string ukuran "BARU, snapshot"
        decimal harga
        int jumlah
    }
    pesanan_riwayat {
        int id PK
        int pesanan_id FK
        string status
        string oleh "pelanggan | admin | sistem"
        string keterangan
        datetime created_at
    }
    pembayaran {
        int id PK
        int pesanan_id FK
        string metode
        decimal jumlah
        string status
    }
    ulasan {
        int id PK
        int produk_id FK
        int user_id FK
        int rating
        text komentar
        text balasan "balasan toko"
    }
    kupon {
        int id PK
        string kode UK
        string tipe
        decimal nilai
        decimal min_belanja
        int kuota
        int terpakai
        boolean aktif
    }
    faq {
        int id PK "BARU"
        string pertanyaan
        text jawaban
        int urutan
        boolean aktif
    }
    alamat {
        int id PK
        int user_id FK
        string label
        string nama_penerima
        string telepon
        string alamat
        string kota
        string kode_pos
        boolean utama
    }
    kode_otp {
        int id PK
        int user_id FK
        string tujuan
        string kode_hash
        datetime kedaluwarsa
        int percobaan
    }
```

## Tabel baru (migrasi `c3a7f1d9e2b4`)

| Tabel | Fungsi | Relasi |
|---|---|---|
| `produk_galeri` | Foto multi-angle utama produk (`src` relatif ke `static/`, mis. `images/rkswatch/...`) + label sudut | `produk_id` → `produk.id` (CASCADE) |
| `produk_warna` | Varian warna/swatch: nama, hex, gambar utama, urutan | `produk_id` → `produk.id` (CASCADE) |
| `produk_warna_galeri` | Galeri multi-angle untuk tiap warna | `warna_id` → `produk_warna.id` (CASCADE) |
| `produk_ukuran` | Pilihan ukuran produk (unik per produk) | `produk_id` → `produk.id` (CASCADE) |
| `produk_highlight` | Poin fitur unggulan untuk tab Deskripsi | `produk_id` → `produk.id` (CASCADE) |
| `faq` | Pertanyaan umum (beranda/bantuan) | — |

Kolom baru pada tabel lama:

- `produk`: `slug`, `sku`, `badge`, `spec_short`, `is_featured`, `is_new`, `best_seller_rank`
- `kategori`: `deskripsi_singkat`, `gambar`
- `keranjang_item`: `warna_id`, `ukuran_id` (opsional, FK `SET NULL`)
- `pesanan_item`: `warna`, `ukuran` (salinan varian saat checkout)

## Alur status pesanan

```
Keranjang → Checkout → MENUNGGU_PEMBAYARAN
   → (pelanggan upload bukti bayar) → PERLU_VERIFIKASI
   → (admin terima) → DIPROSES / DIKIRIM / SIAP_DIAMBIL → SELESAI
   → (admin tolak bukti / pelanggan batal / lewat 24 jam) → DIBATALKAN
```

Setiap perubahan status dicatat di `pesanan_riwayat` (oleh: pelanggan / admin /
sistem) sehingga bisa diaudit — dan aksi admin/pelanggan yang penting ikut
ditulis ke log keamanan untuk Wazuh.

## Pemetaan ke kebutuhan frontend

| Kebutuhan template | Sumber data |
|---|---|
| `produk.swatches` (`name`, `hex`, `image`, `gallery`) | `ProdukWarna` + `ProdukWarnaGaleri` |
| `produk.gallery` (`{src, label}`) | `ProdukGaleri` |
| `produk.highlights` | `ProdukHighlight` |
| `produk.sizes` | `ProdukUkuran` |
| `faq_list` | `Faq` |
| `kategori_meta` (`gambar`, `deskripsi_singkat`) | `Kategori` |
| `products_count` | `Produk.query.count()` |

## Catatan lanjutan (Step berikutnya)

- Seed 21 produk RKSWATCH + 4 kategori (`Smartwatch Harian`, `Smartwatch Olahraga`,
  `Smartwatch Premium`, `Smartband`) dari data desain.
- Aturan unik keranjang tetap `(user_id, produk_id)`; saat checkout bervarian
  diaktifkan, constraint akan diperluas menjadi `(user_id, produk_id, warna_id, ukuran_id)`.
- Path gambar galeri relatif terhadap `static/`; gambar utama produk lama tetap
  memakai `static/uploads/<produk.gambar>`.
