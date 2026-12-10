from conftest import ADMIN_PASSWORD, CUSTOMER_PASSWORD, login
from models import db
from models.kategori import Kategori
from models.produk import Produk
from models.user import User


def seed_produk(app):
    with app.app_context():
        kategori = Kategori(nama="Handphone", slug="handphone", aktif=True)
        db.session.add(kategori)
        db.session.flush()
        produk = Produk(nama_produk="Galaxy Uji", merek="Samsung", kategori="Handphone",
                        kategori_id=kategori.id, harga=1000000, stok=5, gambar="uji.png")
        db.session.add(produk)
        db.session.commit()
        return kategori.id, produk.id


def test_api_publik_dan_error_json(app, client):
    kategori_id, produk_id = seed_produk(app)
    daftar = client.get("/api/v1/produk?q=Galaxy")
    assert daftar.status_code == 200
    assert daftar.get_json()["data"][0]["id"] == produk_id
    assert client.get(f"/api/v1/kategori/{kategori_id}").status_code == 200
    hilang = client.get("/api/v1/produk/999999")
    assert hilang.status_code == 404
    assert hilang.get_json()["error"]["code"] == "not_found"
    assert client.get("/api/v1/profil").status_code == 401


def test_api_keranjang_ownership_dan_profil(app, client):
    _, produk_id = seed_produk(app)
    login(client, "budi@tokoelektronik.id", CUSTOMER_PASSWORD)
    dibuat = client.post("/api/v1/keranjang", json={"produk_id": produk_id, "jumlah": 2})
    assert dibuat.status_code == 201
    item_id = dibuat.get_json()["data"]["id"]
    assert client.patch(f"/api/v1/keranjang/{item_id}", json={"jumlah": 1}).get_json()["data"]["jumlah"] == 1
    assert client.get("/api/v1/profil").get_json()["data"]["email"] == "budi@tokoelektronik.id"
    assert client.patch("/api/v1/profil", json={"nama_lengkap": "Budi Baru"}).status_code == 200
    with app.app_context():
        lain = User(username="lain", nama_lengkap="Pengguna Lain", email="lain@tokoelektronik.id",
                    role=User.ROLE_CUSTOMER)
        lain.set_password(CUSTOMER_PASSWORD)
        db.session.add(lain)
        db.session.commit()
    client.post("/logout")
    login(client, "lain@tokoelektronik.id", CUSTOMER_PASSWORD)
    assert client.patch(f"/api/v1/keranjang/{item_id}", json={"jumlah": 3}).status_code == 404


def test_api_admin_kategori_produk_dan_forbidden(app, client):
    seed_produk(app)
    login(client, "budi@tokoelektronik.id", CUSTOMER_PASSWORD)
    assert client.post("/api/v1/admin/kategori", json={"nama": "Audio"}).status_code == 403
    client.post("/logout")
    login(client, "admin@tokoelektronik.id", ADMIN_PASSWORD)
    kategori = client.post("/api/v1/admin/kategori", json={"nama": "Audio"})
    assert kategori.status_code == 201
    kategori_id = kategori.get_json()["data"]["id"]
    produk = client.post("/api/v1/admin/produk", json={
        "nama_produk": "Headphone Uji", "merek": "Samsung", "kategori": "Audio",
        "harga": 500000, "stok": 3, "gambar": "headphone.png"})
    assert produk.status_code == 201
    assert client.delete(f"/api/v1/admin/kategori/{kategori_id}").status_code == 409
    assert client.get("/api/v1/admin/ringkasan").status_code == 200
    assert client.post("/api/v1/admin/kategori", json={"nama": "A"}).status_code == 422
