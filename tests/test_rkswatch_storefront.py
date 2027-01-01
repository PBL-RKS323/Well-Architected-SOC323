from helpers.seed_rkswatch import isi_katalog_rkswatch
from models import db
from models.produk import Produk


def _seed(app):
    with app.app_context():
        isi_katalog_rkswatch(app)


def test_beranda_menampilkan_produk_unggulan_dan_faq_dari_db(app, client):
    _seed(app)
    html = client.get("/").get_data(as_text=True)
    assert "RKSWATCH" in html
    # Produk unggulan (is_featured) tampil di hero & grid; seed punya 4 unggulan
    assert "RKSWATCH Active S1" in html
    assert "RKSWATCH Elite X" in html
    assert html.count('aria-roledescription="slide"') == 4
    # Kategori RKSWATCH tampil di bagian kategori
    assert "Smartwatch Harian" in html and "Smartband" in html
    # FAQ berasal dari tabel faq
    assert "Bagaimana cara mengklaim garansi resmi RKSWATCH 24 bulan?" in html
    assert "Ekosistem RKSWATCH" in html


def test_jelajah_rkswatch_filter_dan_pencarian(app, client):
    _seed(app)
    html = client.get("/jelajah?kategori=Smartwatch+Harian").get_data(as_text=True)
    assert "5 produk ditemukan" in html

    html = client.get("/jelajah?merek=RKSWATCH&q=elite").get_data(as_text=True)
    assert "RKSWATCH Elite X" in html
    assert "1 produk ditemukan" in html

    # Merek lama yang tidak ada di katalog tidak ditampilkan di pilihan filter
    html = client.get("/jelajah").get_data(as_text=True)
    assert ">RKSWATCH</option>" in html
    assert ">Samsung</option>" not in html


def test_detail_produk_menampilkan_galeri_swatch_dan_highlight(app, client):
    _seed(app)
    with app.app_context():
        produk = Produk.query.filter_by(slug="smartvyn-active-s1").one()
        pid = produk.id
    html = client.get(f"/produk/{pid}").get_data(as_text=True)
    assert "RKSWATCH Active S1" in html
    assert "Rp 1.899.000" in html
    # Galeri multi-angle (minimal 2 gambar + thumbnail)
    assert "images/rkswatch/smartwatch-harian/silver-mist/front.jpg" in html
    assert "data-gallery-next" in html
    # Varian warna
    assert "Warna:" in html and "Silver Mist" in html and "Matte Graphite Black" in html
    # Fitur unggulan dari ProdukHighlight
    assert "Fitur Unggulan" in html and "crown putar" in html
    # Spesifikasi dari seed
    assert "Bentuk Case" in html


def test_admin_produk_menampilkan_katalog_rkswatch(app, client):
    _seed(app)
    from conftest import login, ADMIN_PASSWORD
    login(client, "admin@tokoelektronik.id", ADMIN_PASSWORD)
    html = client.get("/admin/produk?q=Active").get_data(as_text=True)
    assert "RKSWATCH Active S1" in html
