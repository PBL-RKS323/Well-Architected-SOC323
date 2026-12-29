# Smartvyn - Frontend Website (Python Flask)

Implementasi frontend website e-commerce dan panel admin **Smartvyn** berdasarkan 20 halaman desain Figma **PBL 323 - new**, dibangun menggunakan **Python Flask**, **Jinja2**, **HTML5**, **CSS3**, **Vanilla JavaScript**, dan **Lucide Icons**.

## Cara Menjalankan secara Lokal

```bash
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Buka browser dan kunjungi `http://127.0.0.1:5000`.

## Daftar Halaman (20 Route)

### Storefront & Akun Pelanggan
- `/` - Beranda (Homepage)
- `/produk` - Katalog Produk
- `/produk/<slug>` - Detail Produk (contoh: `/produk/smartvyn-elite-x`)
- `/kategori` - Kategori & Tabel Perbandingan
- `/keranjang` - Keranjang Belanja (step 1)
- `/checkout` - Checkout & Pengiriman (step 2)
- `/konfirmasi-pesanan` - Konfirmasi Pesanan & Ulasan (step 3)
- `/tentang` - Tentang Smartvyn
- `/bantuan` - Pusat Bantuan & FAQ
- `/masuk` & `/daftar` - Login & Register
- `/akun` - Akun & Riwayat Pesanan
- `/akun/profil` - Profil Saya
- `/akun/wishlist` - Wishlist Saya

### Panel Admin (`/admin`)
- `/admin` - Dasbor Admin
- `/admin/produk` - Manajemen Produk
- `/admin/pesanan` - Daftar Pesanan
- `/admin/ulasan` - Ulasan Pelanggan
- `/admin/laporan` - Laporan Transaksi
- `/admin/pengguna` - Pengguna
- `/admin/pengaturan` - Pengaturan & Keamanan

## Struktur Folder
```text
smartvyn_flask/
├── app.py
├── config.py
├── data.py
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── admin_base.html
│   ├── index.html
│   ├── components/
│   │   ├── logo.html
│   │   └── product_card.html
│   └── pages/
│       ├── catalog.html
│       ├── product_detail.html
│       ├── categories.html
│       ├── cart.html
│       ├── checkout.html
│       ├── order_confirmation.html
│       ├── about.html
│       ├── support.html
│       ├── auth.html
│       ├── account_orders.html
│       ├── profile.html
│       ├── wishlist.html
│       └── admin/
│           ├── dashboard.html
│           ├── products.html
│           ├── orders.html
│           ├── reviews.html
│           ├── reports.html
│           ├── users.html
│           └── settings.html
└── static/
    ├── css/
    │   ├── style.css
    │   ├── admin.css
    │   └── responsive.css
    ├── js/
    │   └── main.js
    ├── images/
    └── icons/
```
