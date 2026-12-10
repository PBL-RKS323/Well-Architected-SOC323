"""REST API versi 1 untuk aplikasi yang sama."""
from flask import Blueprint

from controllers import api_controller

api_bp = Blueprint("api", __name__, url_prefix="/api/v1")


@api_bp.get("/csrf-token")
def csrf_token():
    return api_controller.csrf_token()


@api_bp.get("/produk")
def produk_list():
    return api_controller.produk_list()


@api_bp.get("/produk/<int:produk_id>")
def produk_detail(produk_id):
    return api_controller.produk_detail(produk_id)


@api_bp.get("/kategori")
def kategori_list():
    return api_controller.kategori_list()


@api_bp.get("/kategori/<int:kategori_id>")
def kategori_detail(kategori_id):
    return api_controller.kategori_detail(kategori_id)


@api_bp.post("/admin/kategori")
def admin_kategori_create():
    return api_controller.admin_kategori_create()


@api_bp.route("/admin/kategori/<int:kategori_id>", methods=["PUT", "PATCH"])
def admin_kategori_update(kategori_id):
    return api_controller.admin_kategori_update(kategori_id)


@api_bp.delete("/admin/kategori/<int:kategori_id>")
def admin_kategori_delete(kategori_id):
    return api_controller.admin_kategori_delete(kategori_id)


@api_bp.post("/admin/produk")
def admin_produk_create():
    return api_controller.admin_produk_create()


@api_bp.route("/admin/produk/<int:produk_id>", methods=["PUT", "PATCH"])
def admin_produk_update(produk_id):
    return api_controller.admin_produk_update(produk_id)


@api_bp.delete("/admin/produk/<int:produk_id>")
def admin_produk_delete(produk_id):
    return api_controller.admin_produk_delete(produk_id)


@api_bp.get("/keranjang")
def keranjang_list():
    return api_controller.keranjang_list()


@api_bp.post("/keranjang")
def keranjang_create():
    return api_controller.keranjang_create()


@api_bp.patch("/keranjang/<int:item_id>")
def keranjang_update(item_id):
    return api_controller.keranjang_update(item_id)


@api_bp.delete("/keranjang/<int:item_id>")
def keranjang_delete(item_id):
    return api_controller.keranjang_delete(item_id)


@api_bp.get("/pesanan")
def pesanan_list():
    return api_controller.pesanan_list()


@api_bp.get("/pesanan/<kode>")
def pesanan_detail(kode):
    return api_controller.pesanan_detail(kode)


@api_bp.get("/profil")
def profil():
    return api_controller.profil()


@api_bp.patch("/profil")
def profil_update():
    return api_controller.profil_update()


@api_bp.get("/admin/ringkasan")
def admin_ringkasan():
    return api_controller.admin_ringkasan()


@api_bp.get("/admin/pesanan")
def admin_pesanan_list():
    return api_controller.admin_pesanan_list()
