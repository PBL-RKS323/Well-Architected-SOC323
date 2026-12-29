from models import db


class ProdukHighlight(db.Model):
    """Poin fitur unggulan singkat produk (tab Deskripsi halaman detail)."""
    __tablename__ = "produk_highlight"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    produk_id = db.Column(db.Integer, db.ForeignKey("produk.id", ondelete="CASCADE"), nullable=False, index=True)
    teks = db.Column(db.String(200), nullable=False)
    urutan = db.Column(db.Integer, nullable=False, default=0)

    produk = db.relationship("Produk", back_populates="highlight_list")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
