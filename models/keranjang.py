from models import db, utcnow


class KeranjangItem(db.Model):
    __tablename__ = "keranjang_item"
    __table_args__ = (db.UniqueConstraint("user_id", "produk_id", name="uq_keranjang_user_produk"),)

    MAKS_PER_PRODUK = 5  # batas pembelian satu produk dalam satu pesanan

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    produk_id = db.Column(db.Integer, db.ForeignKey("produk.id", ondelete="CASCADE"), nullable=False)
    # Varian yang dipilih pelanggan (opsional; NULL = tidak memilih varian)
    warna_id = db.Column(db.Integer, db.ForeignKey("produk_warna.id", ondelete="SET NULL"), nullable=True, index=True)
    ukuran_id = db.Column(db.Integer, db.ForeignKey("produk_ukuran.id", ondelete="SET NULL"), nullable=True, index=True)
    jumlah = db.Column(db.Integer, nullable=False, default=1)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    produk = db.relationship("Produk")
    warna = db.relationship("ProdukWarna")
    ukuran = db.relationship("ProdukUkuran")

    @property
    def batas(self):
        """Jumlah maksimal yang boleh ada di keranjang untuk item ini."""
        return min(self.produk.stok, self.MAKS_PER_PRODUK)

    @property
    def subtotal(self):
        return self.produk.harga * self.jumlah
