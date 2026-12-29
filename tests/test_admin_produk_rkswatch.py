from conftest import login, produk_data, ADMIN_PASSWORD
from models import db
from models.kategori import Kategori
from models.produk import Produk


def _siapkan_kategori(app):
    with app.app_context():
        db.session.add(Kategori(nama="Smartwatch Harian", slug="smartwatch-harian", aktif=True, urutan=1))
        db.session.commit()


def _tambah(client, **over):
    data = produk_data(
        nama_produk="RKSWATCH Uji S1", merek="RKSWATCH", kategori="Smartwatch Harian",
        harga="1899000", slug="rkswatch-uji-s1", sku="RKS-UJI-S1", badge="Terlaris",
        spec_short="Bodi kotak membulat", is_featured="y", is_new="y", best_seller_rank="2",
    )
    data.update(over)
    return client.post("/admin/produk/tambah", data=data, content_type="multipart/form-data")


def test_tambah_produk_dengan_kolom_rkswatch(app, client):
    _siapkan_kategori(app)
    login(client, "admin@tokoelektronik.id", ADMIN_PASSWORD)
    resp = _tambah(client)
    assert resp.status_code == 302, resp.get_data(as_text=True)
    with app.app_context():
        p = Produk.query.filter_by(slug="rkswatch-uji-s1").one()
        pid = p.id
        assert p.merek == "RKSWATCH" and p.sku == "RKS-UJI-S1" and p.badge == "Terlaris"
        assert p.spec_short == "Bodi kotak membulat"
        assert p.is_featured is True and p.is_new is True and p.best_seller_rank == 2
        assert p.kategori_id is not None

    html = client.get(f"/admin/produk/{pid}/edit").get_data(as_text=True)
    assert 'name="slug"' in html and "RKS-UJI-S1" in html and 'name="is_featured"' in html


def test_slug_duplikat_ditolak(app, client):
    _siapkan_kategori(app)
    login(client, "admin@tokoelektronik.id", ADMIN_PASSWORD)
    assert _tambah(client).status_code == 302
    resp = _tambah(client, nama_produk="RKSWATCH Lain", slug="rkswatch-uji-s1")
    assert resp.status_code == 200
    assert "Slug sudah dipakai produk lain" in resp.get_data(as_text=True)
    with app.app_context():
        assert Produk.query.count() == 1


def test_edit_produk_ubah_kolom_rkswatch(app, client):
    _siapkan_kategori(app)
    login(client, "admin@tokoelektronik.id", ADMIN_PASSWORD)
    _tambah(client)
    with app.app_context():
        pid = Produk.query.one().id
    resp = client.post(f"/admin/produk/{pid}/edit", data=produk_data(
        nama_produk="RKSWATCH Uji S1", merek="RKSWATCH", kategori="Smartwatch Harian",
        harga="1999000", slug="rkswatch-uji-s1", sku="RKS-UJI-S2", badge="Premium",
        spec_short="Baru", best_seller_rank="1",
    ), content_type="multipart/form-data")
    assert resp.status_code == 302, resp.get_data(as_text=True)
    with app.app_context():
        p = db.session.get(Produk, pid)
        assert p.sku == "RKS-UJI-S2" and p.badge == "Premium" and p.spec_short == "Baru"
        assert p.best_seller_rank == 1 and p.is_featured is False
