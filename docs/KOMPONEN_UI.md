# Panduan Komponen Desain Antarmuka RKSWATCH

Disusun oleh: **Intan Sri Diana** (Frontend dan Desain UI/UX)
Proyek: PBL Rekayasa Keamanan Siber (RKS 323), Politeknik Negeri Batam

---

## 1. Palet Warna RKSWATCH & Aksesibilitas

Seluruh palet warna dikonfigurasikan melalui **Tailwind CSS v4** (`@theme`) di `templates/base.html`:

- **Brand Blue (`#0A66C2`)**: Warna aksen utama RKSWATCH (indikator aktif, badge diskon, link aksi, dan fokus input).
- **Brand Blue Dark (`#084D93`)**: Warna hover untuk aksi beraksen biru.
- **Brand Soft (`#EBF3FE`)**: Latar belakang chip kategori, badge koleksi, dan menu aktif sidebar admin.
- **Dark Primary (`#141414`)**: Warna tombol CTA utama (Lihat Produk, Keranjang, Masuk) dengan hover `#27272A`.
- **Price Amber (`#B45309`)**: Warna penegasan harga produk.
- **Ink Primary (`#111827`)**: Warna teks utama berlatar putih.
- **Muted Slate (`#6B7280`)**: Warna label form, teks sekunder, spesifikasi, dan metadata tanggal.
- **Soft Light (`#F7F8FA`)**: Latar belakang halaman untuk kesan minimalis dan bersih.
- **Coral Alert (`#DC2626`)**: Warna pesan galat validasi, stok habis, dan tindakan hapus.

---

## 2. Tipografi & Skala Hirarki

- **Display & Body**: Menggunakan font **Inter** (bobot 400, 500, 600, 700, 800) agar seluruh halaman toko, form, dan panel admin konsisten dan mudah dibaca.

---

## 3. Komponen Antarmuka RKSWATCH Utama

1. **Navbar Sticky Minimalis (`templates/layouts/toko.html`)**:
   - Menampilkan logo resmi RKSWATCH (`static/images/rkswatch/logo.png`), navigasi utama, kolom pencarian, tombol favorit, keranjang, dan menu akun.
2. **Kartu Produk (`templates/_produk.html`)**:
   - Rasio gambar `aspect-square` dengan `object-contain` di dalam wadah putih `rounded-2xl`.
   - Badge diskon (`-X%`) atau status `Habis`, tombol favorit, harga berwarna amber (`text-price`), dan tombol tambah keranjang bulat berwarna gelap (`bg-dark`).
   - Mendukung fallback `produk.swatches` untuk pilihan warna saat backend menyediakannya.
3. **Halaman Detail Produk (`templates/toko/detail.html`)**:
   - Layout dua kolom proporsional (*one-screen desktop*) dengan galeri putih di kiri dan informasi produk serta kontrol pembelian di kanan.
   - Mendukung fallback multi-angle (`produk.gallery`), `produk.swatches`, dan `produk.highlights`. Lihat [docs/FRONTEND-KEBUTUHAN-BACKEND.md](FRONTEND-KEBUTUHAN-BACKEND.md).
   - Tab `Deskripsi`, `Spesifikasi`, dan `Pengiriman & Garansi` di bawah area utama, diikuti ulasan pembeli dan produk terkait.
4. **Footer Partner**:
   - Grid metode pembayaran dan jasa pengiriman menggunakan aset lokal `static/images/footer/`.
5. **Panel Admin (`templates/layouts/admin.html`)**:
   - Sidebar bersih dengan logo RKSWATCH tanpa sublabel tambahan, indikator menu aktif biru lembut (`#EBF3FE` / `#0A66C2`), serta navigasi responsif untuk perangkat seluler.
