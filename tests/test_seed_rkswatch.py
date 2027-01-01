import os

from models import db
from models.faq import Faq
from models.kategori import Kategori
from models.produk import Produk


def test_seed_rkswatch_mengisi_katalog_dan_varian(app):
    runner = app.test_cli_runner()
    hasil = runner.invoke(args=["seed-rkswatch"])
    assert "21 produk RKSWATCH ditambahkan, 4 kategori, 5 FAQ" in hasil.output

    with app.app_context():
        assert Produk.query.filter_by(merek="RKSWATCH").count() == 21
        slugs = {k.slug for k in Kategori.query.filter(Kategori.slug.in_(
            ["smartwatch-harian", "smartwatch-olahraga", "smartwatch-premium", "smartband"])).all()}
        assert len(slugs) == 4
        assert Faq.query.count() == 5

        produk = Produk.query.filter_by(slug="smartvyn-active-s1").one()
        assert produk.merek == "RKSWATCH" and produk.sku == "RKS-ACT-S1"
        assert produk.kategori == "Smartwatch Harian" and produk.kategori_id is not None
        assert len(produk.gallery) == 4
        assert produk.gallery[0]["src"].startswith("images/rkswatch/")
        assert produk.gallery[0]["label"] == "Depan"
        assert len(produk.swatches) == 3
        assert produk.swatches[0].hex.startswith("#")
        assert produk.swatches[0].gallery
        assert produk.sizes == ["Standar"]
        assert len(produk.highlights) >= 1
        assert produk.daftar_spesifikasi  # "Nama: Nilai" terisi
        assert os.path.isfile(os.path.join(app.config["UPLOAD_FOLDER"], produk.gambar))

        kategori = Kategori.query.filter_by(slug="smartwatch-harian").one()
        assert kategori.deskripsi_singkat and kategori.gambar.startswith("images/rkswatch/")


def test_seed_rkswatch_idempoten(app):
    runner = app.test_cli_runner()
    runner.invoke(args=["seed-rkswatch"])
    hasil = runner.invoke(args=["seed-rkswatch"])
    assert "0 produk RKSWATCH ditambahkan" in hasil.output
    with app.app_context():
        assert Produk.query.filter_by(merek="RKSWATCH").count() == 21
        assert Faq.query.count() == 5


def test_seed_menyelaraskan_jawaban_faq_tanpa_duplikat(app):
    runner = app.test_cli_runner()
    runner.invoke(args=["seed-rkswatch"])
    with app.app_context():
        faq = Faq.query.filter(Faq.pertanyaan.like("Berapa lama estimasi pengiriman%")).one()
        faq.jawaban = "Teks lama yang salah."
        db.session.commit()
        fid = faq.id

    runner.invoke(args=["seed-rkswatch"])
    with app.app_context():
        assert Faq.query.count() == 5
        faq = db.session.get(Faq, fid)
        assert "Express Same-Day untuk area Batam" in faq.jawaban
        assert "Jabodetabek" not in faq.jawaban
        garansi = Faq.query.filter(Faq.pertanyaan.like("Bagaimana cara mengklaim garansi%")).one()
        assert "formulir di samping" not in garansi.jawaban
