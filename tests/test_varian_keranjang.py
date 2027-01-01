from conftest import login, CUSTOMER_PASSWORD
from helpers.seed_rkswatch import isi_katalog_rkswatch
from models.keranjang import KeranjangItem
from models.pesanan import Pesanan, PesananItem
from models.produk import Produk


def _seed(app):
    with app.app_context():
        isi_katalog_rkswatch(app)
        p = Produk.query.filter_by(slug="smartvyn-active-s1").one()
        lain = Produk.query.filter_by(slug="smartvyn-elite-x").one()
        return (p.id, [w.id for w in p.warna_list], [w.nama for w in p.warna_list],
                [u.id for u in p.ukuran_list], lain.warna_list[0].id)


def test_detail_menampilkan_input_varian(app, client):
    _seed(app)
    with app.app_context():
        pid = Produk.query.filter_by(slug="smartvyn-active-s1").one().id
    login(client, "budi@tokoelektronik.id", CUSTOMER_PASSWORD)
    html = client.get(f"/produk/{pid}").get_data(as_text=True)
    assert "data-warna-pilihan" in html and 'name="warna_id"' in html
    assert 'name="ukuran_id"' in html
    assert "js/rkswatch-variant.js" in html


def test_tambah_keranjang_dengan_warna_dan_ukuran_pilihan(app, client):
    pid, warna_ids, warna_nama, ukuran_ids, _ = _seed(app)
    login(client, "budi@tokoelektronik.id", CUSTOMER_PASSWORD)
    resp = client.post(f"/keranjang/tambah/{pid}", data={
        "jumlah": "1", "warna_id": str(warna_ids[1]), "ukuran_id": str(ukuran_ids[0]),
    })
    assert resp.status_code == 302
    with app.app_context():
        item = KeranjangItem.query.one()
        assert item.produk_id == pid
        assert item.warna_id == warna_ids[1]
        assert item.ukuran_id == ukuran_ids[0]


def test_varian_tidak_sah_jatuh_ke_varian_pertama(app, client):
    pid, warna_ids, _, ukuran_ids, warna_produk_lain = _seed(app)
    login(client, "budi@tokoelektronik.id", CUSTOMER_PASSWORD)
    # warna_id milik produk lain harus diabaikan
    client.post(f"/keranjang/tambah/{pid}", data={"jumlah": "1", "warna_id": str(warna_produk_lain)})
    with app.app_context():
        item = KeranjangItem.query.one()
        assert item.warna_id == warna_ids[0]
        assert item.ukuran_id == ukuran_ids[0]


def test_checkout_menyimpan_snapshot_varian(app, client):
    pid, warna_ids, warna_nama, _, _ = _seed(app)
    login(client, "budi@tokoelektronik.id", CUSTOMER_PASSWORD)
    client.post(f"/keranjang/tambah/{pid}", data={"jumlah": "2", "warna_id": str(warna_ids[1])})
    resp = client.post("/checkout", data={
        "metode_pengiriman": "ambil",
        "metode_pembayaran": "transfer",
        "nama_penerima": "Budi Santoso",
        "telepon": "081234567890",
    }, follow_redirects=True)
    assert resp.status_code == 200
    with app.app_context():
        pesanan = Pesanan.query.one()
        kode = pesanan.kode
        item = PesananItem.query.filter_by(pesanan_id=pesanan.id).one()
        assert item.warna == warna_nama[1]
        assert item.ukuran == "Standar"
        assert item.jumlah == 2
    # Varian tampil di halaman detail pesanan
    html = client.get(f"/pesanan/{kode}").get_data(as_text=True)
    assert warna_nama[1] in html
