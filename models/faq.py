from models import db, utcnow


class Faq(db.Model):
    """Pertanyaan umum (FAQ) yang tampil di halaman beranda/bantuan."""
    __tablename__ = "faq"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    pertanyaan = db.Column(db.String(255), nullable=False)
    jawaban = db.Column(db.Text, nullable=False)
    urutan = db.Column(db.Integer, nullable=False, default=0)
    aktif = db.Column(db.Boolean, nullable=False, default=True, server_default=db.true())
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
