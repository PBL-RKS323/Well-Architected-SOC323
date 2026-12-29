from models import db


class ProdukGaleri(db.Model):
    """Galeri multi-angle produk (foto utama produk dari berbagai sudut).

    `src` adalah path relatif terhadap folder `static/`, misalnya
    `images/rkswatch/smartwatch-harian/silver-mist/front.jpg`.
    """
    __tablename__ = "produk_galeri"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    produk_id = db.Column(db.Integer, db.ForeignKey("produk.id", ondelete="CASCADE"), nullable=False, index=True)
    src = db.Column(db.String(255), nullable=False)
    label = db.Column(db.String(40), nullable=True)  # mis. "Depan", "3/4 Kanan", "Samping"
    urutan = db.Column(db.Integer, nullable=False, default=0)

    produk = db.relationship("Produk", back_populates="galeri_list")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
