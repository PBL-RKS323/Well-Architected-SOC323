from conftest import ADMIN_PASSWORD, login
from models import db
from models.kategori import Kategori
from models.produk import Produk


def test_crud_kategori_admin(app, client):
    login(client, "admin@tokoelektronik.id", ADMIN_PASSWORD)
    respons = client.post("/admin/kategori/tambah", data={
        "nama": "Audio", "slug": "", "ikon": "headphones", "deskripsi": "Perangkat audio",
        "urutan": "6", "aktif": "y"})
    assert respons.status_code == 302
    with app.app_context():
        kategori = Kategori.query.filter_by(nama="Audio").one()
        assert kategori.slug == "audio"
        kategori_id = kategori.id
    respons = client.post(f"/admin/kategori/{kategori_id}/edit", data={
        "nama": "Audio Premium", "slug": "audio-premium", "ikon": "headphones",
        "deskripsi": "", "urutan": "7", "aktif": "y"})
    assert respons.status_code == 302
    with app.app_context():
        assert db.session.get(Kategori, kategori_id).nama == "Audio Premium"
    assert client.post(f"/admin/kategori/{kategori_id}/hapus").status_code == 302
    with app.app_context():
        assert db.session.get(Kategori, kategori_id) is None


def test_kategori_dipakai_tidak_bisa_dihapus(app, client):
    with app.app_context():
        kategori = Kategori(nama="Handphone", slug="handphone")
        db.session.add(kategori)
        db.session.flush()
        db.session.add(Produk(nama_produk="Galaxy Uji", merek="Samsung", kategori="Handphone",
                              kategori_id=kategori.id, harga=1000000, stok=1, gambar="uji.png"))
        db.session.commit()
        kategori_id = kategori.id
    login(client, "admin@tokoelektronik.id", ADMIN_PASSWORD)
    client.post(f"/admin/kategori/{kategori_id}/hapus")
    with app.app_context():
        assert db.session.get(Kategori, kategori_id) is not None
