from models import db
from models.faq import Faq
from models.produk import Produk
from models.produk_galeri import ProdukGaleri
from models.produk_highlight import ProdukHighlight
from models.produk_ukuran import ProdukUkuran
from models.produk_warna import ProdukWarna
from models.produk_warna_galeri import ProdukWarnaGaleri


def _produk_dengan_detail():
    produk = Produk(
        nama_produk="RKSWATCH Active S1", merek="RKSWATCH", kategori="Smartwatch Harian",
        harga=1899000, stok=5, gambar="a.png", slug="smartvyn-active-s1", sku="RKS-ACT-S1",
        badge="Terlaris", spec_short="Bodi kotak membulat", is_featured=True,
    )
    produk.galeri_list = [
        ProdukGaleri(src="images/rkswatch/a/front.jpg", label="Depan", urutan=1),
        ProdukGaleri(src="images/rkswatch/a/side.jpg", label="Samping", urutan=2),
    ]
    warna = ProdukWarna(nama="Midnight Black", kode_warna="#242628",
                        gambar="images/rkswatch/a/front.jpg", urutan=1)
    warna.galeri_list.append(ProdukWarnaGaleri(src="images/rkswatch/a/angle.jpg", label="3/4 Kanan", urutan=1))
    produk.warna_list.append(warna)
    produk.ukuran_list = [ProdukUkuran(nama="Standar", urutan=1)]
    produk.highlight_list = [ProdukHighlight(teks="Layar AMOLED", urutan=1)]
    return produk


def test_properti_katalog_rkswatch(app):
    with app.app_context():
        db.session.add(_produk_dengan_detail())
        db.session.commit()
        p = Produk.query.filter_by(slug="smartvyn-active-s1").one()
        assert p.gallery == [
            {"src": "images/rkswatch/a/front.jpg", "label": "Depan"},
            {"src": "images/rkswatch/a/side.jpg", "label": "Samping"},
        ]
        assert [s.name for s in p.swatches] == ["Midnight Black"]
        assert p.swatches[0].hex == "#242628"
        assert p.swatches[0].image == "images/rkswatch/a/front.jpg"
        assert p.swatches[0].gallery == [{"src": "images/rkswatch/a/angle.jpg", "label": "3/4 Kanan"}]
        assert p.sizes == ["Standar"]
        assert p.highlights == ["Layar AMOLED"]


def test_hapus_produk_menghapus_varian_galeri_dan_highlight(app):
    with app.app_context():
        p = _produk_dengan_detail()
        db.session.add(p)
        db.session.commit()
        db.session.delete(p)
        db.session.commit()
        assert ProdukGaleri.query.count() == 0
        assert ProdukWarna.query.count() == 0
        assert ProdukWarnaGaleri.query.count() == 0
        assert ProdukUkuran.query.count() == 0
        assert ProdukHighlight.query.count() == 0


def test_faq_aktif_default(app):
    with app.app_context():
        db.session.add(Faq(pertanyaan="Garansi berapa lama?", jawaban="24 bulan.", urutan=1))
        db.session.commit()
        assert Faq.query.one().aktif is True
