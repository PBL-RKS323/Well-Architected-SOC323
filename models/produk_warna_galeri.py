from models import db


class ProdukWarnaGaleri(db.Model):
    """Foto multi-angle untuk satu varian warna (path relatif terhadap folder `static/`)."""
    __tablename__ = "produk_warna_galeri"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    warna_id = db.Column(db.Integer, db.ForeignKey("produk_warna.id", ondelete="CASCADE"), nullable=False, index=True)
    src = db.Column(db.String(255), nullable=False)
    label = db.Column(db.String(40), nullable=True)
    urutan = db.Column(db.Integer, nullable=False, default=0)

    warna = db.relationship("ProdukWarna", back_populates="galeri_list")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
