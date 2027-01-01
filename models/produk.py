from models import db, utcnow


class Produk(db.Model):
    __tablename__ = "produk"

    # Merek elektronik yang dijual toko (handphone, laptop, dll). Merek diparodikan untuk menghindari hak cipta.
    # RKSWATCH adalah lini smartwatch/smartband resmi toko (desain frontend 2026).
    MEREK = [
        "RKSWATCH",
        "Apel", "Samsul", "Siomi", "Lenopo", "Asos", "Del", "HaPe", "Aser",
        "Apple", "Samsung", "Xiaomi", "Lenovo", "Asus", "Dell", "HP", "Acer"
    ]
    KATEGORI = ["Handphone", "Laptop", "Smartwatch", "Tablet", "Audio", "Aksesoris"]
    STOK_MENIPIS = 5

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nama_produk = db.Column(db.String(100), nullable=False)
    merek = db.Column(db.String(50), nullable=False)
    kategori = db.Column(db.String(30), nullable=False)
    kategori_id = db.Column(db.Integer, db.ForeignKey("kategori.id", ondelete="SET NULL"), nullable=True, index=True)
    harga = db.Column(db.Numeric(12, 2), nullable=False)
    harga_normal = db.Column(db.Numeric(12, 2), nullable=True)  # harga sebelum diskon (opsional)
    stok = db.Column(db.Integer, nullable=False, default=0)
    deskripsi = db.Column(db.Text, nullable=True)
    # Satu spesifikasi per baris dengan format "Nama: Nilai", mis. "Prosesor: Apple M4"
    spesifikasi = db.Column(db.Text, nullable=True)
    garansi = db.Column(db.String(100), nullable=True)  # mis. "Garansi resmi 1 tahun"
    gambar = db.Column(db.String(255), nullable=False)
    # --- Field katalog RKSWATCH (ditambahkan untuk desain frontend 2026) ---
    slug = db.Column(db.String(120), nullable=True, unique=True, index=True)  # mis. "smartvyn-active-s1"
    sku = db.Column(db.String(50), nullable=True, index=True)  # mis. "RKS-ACT-S1"
    badge = db.Column(db.String(40), nullable=True)  # mis. "Terlaris", "Premium", "Baru"
    spec_short = db.Column(db.String(255), nullable=True)  # ringkasan singkat di bawah nama produk
    is_featured = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    is_new = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    best_seller_rank = db.Column(db.Integer, nullable=True)  # 1 = terlaris
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    # Relasi detail produk (galeri multi-angle, varian warna, ukuran, highlight)
    galeri_list = db.relationship("ProdukGaleri", back_populates="produk", cascade="all, delete-orphan",
                                  order_by="ProdukGaleri.urutan", lazy="selectin")
    warna_list = db.relationship("ProdukWarna", back_populates="produk", cascade="all, delete-orphan",
                                 order_by="ProdukWarna.urutan", lazy="selectin")
    ukuran_list = db.relationship("ProdukUkuran", back_populates="produk", cascade="all, delete-orphan",
                                  order_by="ProdukUkuran.urutan", lazy="selectin")
    highlight_list = db.relationship("ProdukHighlight", back_populates="produk", cascade="all, delete-orphan",
                                     order_by="ProdukHighlight.urutan", lazy="selectin")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def gallery(self):
        """Galeri multi-angle sebagai list dict `{src, label}` (path relatif terhadap `static/`)."""
        return [{"src": g.src, "label": g.label or ""} for g in self.galeri_list]

    @property
    def swatches(self):
        """Varian warna/swatch produk (objek ProdukWarna dengan atribut name, hex, image, gallery)."""
        return list(self.warna_list)

    @property
    def sizes(self):
        """Daftar nama ukuran yang tersedia untuk produk ini."""
        return [u.nama for u in self.ukuran_list]

    @property
    def highlights(self):
        """Poin fitur unggulan untuk tab Deskripsi."""
        return [h.teks for h in self.highlight_list]

    @property
    def diskon_persen(self):
        """Persentase diskon dibulatkan, 0 jika tidak ada harga normal yang lebih tinggi."""
        if self.harga_normal and self.harga_normal > self.harga:
            return round((1 - self.harga / self.harga_normal) * 100)
        return 0

    @property
    def hemat(self):
        """Selisih harga normal dan harga jual (0 jika tidak diskon)."""
        return self.harga_normal - self.harga if self.diskon_persen else 0

    @property
    def daftar_spesifikasi(self):
        """Baris "Nama: Nilai" menjadi pasangan (nama, nilai) untuk tabel. Baris tanpa titik dua
        tetap ditampilkan dengan nama kosong."""
        hasil = []
        for baris in (self.spesifikasi or "").splitlines():
            baris = baris.strip()
            if not baris:
                continue
            nama, pemisah, nilai = baris.partition(":")
            hasil.append((nama.strip(), nilai.strip()) if pemisah and nilai.strip() else ("", baris))
        return hasil

    @property
    def ringkasan_spesifikasi(self):
        """3 nilai spesifikasi pertama untuk baris singkat di bawah nama, mis. "Apple M4 · 16GB · 512GB"."""
        return " · ".join(nilai for _, nilai in self.daftar_spesifikasi[:3])
