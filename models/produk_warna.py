from models import db


class ProdukWarna(db.Model):
    """Varian warna/swatch produk (mis. Midnight Black, Silver Mist).

    Template RKSWATCH memakai atribut `name`, `hex`, `image`, dan `gallery`
    (lihat docs/FRONTEND-KEBUTUHAN-BACKEND.md); properti di bawah menerjemahkan
    kolom berbahasa Indonesia ke nama tersebut.
    """
    __tablename__ = "produk_warna"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    produk_id = db.Column(db.Integer, db.ForeignKey("produk.id", ondelete="CASCADE"), nullable=False, index=True)
    nama = db.Column(db.String(60), nullable=False)
    kode_warna = db.Column(db.String(9), nullable=True)  # hex, mis. "#242628"
    gambar = db.Column(db.String(255), nullable=True)  # path relatif terhadap static/
    urutan = db.Column(db.Integer, nullable=False, default=0)

    produk = db.relationship("Produk", back_populates="warna_list")
    galeri_list = db.relationship(
        "ProdukWarnaGaleri",
        back_populates="warna",
        cascade="all, delete-orphan",
        order_by="ProdukWarnaGaleri.urutan",
        lazy="selectin",
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    @property
    def name(self):
        return self.nama

    @property
    def hex(self):
        return self.kode_warna

    @property
    def image(self):
        return self.gambar

    @property
    def gallery(self):
        return [{"src": g.src, "label": g.label or ""} for g in self.galeri_list]
