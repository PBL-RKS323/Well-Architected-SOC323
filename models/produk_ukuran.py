from models import db


class ProdukUkuran(db.Model):
    """Pilihan ukuran produk (mis. S, M, L atau 'Standar')."""
    __tablename__ = "produk_ukuran"
    __table_args__ = (db.UniqueConstraint("produk_id", "nama", name="uq_produk_ukuran_produk_nama"),)

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    produk_id = db.Column(db.Integer, db.ForeignKey("produk.id", ondelete="CASCADE"), nullable=False, index=True)
    nama = db.Column(db.String(30), nullable=False)
    urutan = db.Column(db.Integer, nullable=False, default=0)

    produk = db.relationship("Produk", back_populates="ukuran_list")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
