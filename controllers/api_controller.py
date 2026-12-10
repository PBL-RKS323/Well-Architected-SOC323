import logging
import os
import re
from decimal import Decimal, InvalidOperation

from flask import g, jsonify, request
from flask_wtf.csrf import generate_csrf
from sqlalchemy import or_, select

from controllers.kategori_controller import buat_slug, _slug_unik
from controllers.toko_controller import _escape_like
from helpers.security_logger import log_event
from models import db
from models.kategori import Kategori
from models.keranjang import KeranjangItem
from models.pesanan import Pesanan
from models.produk import Produk
from models.user import User


def ok(data, status=200, meta=None):
    body = {"data": data}
    if meta is not None:
        body["meta"] = meta
    return jsonify(body), status


def error(status, code, message, details=None):
    body = {"error": {"code": code, "message": message}}
    if details:
        body["error"]["details"] = details
    return jsonify(body), status


def body_json():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else None


def pagination_args():
    page = request.args.get("page", 1, type=int) or 1
    per_page = request.args.get("per_page", 20, type=int) or 20
    return max(page, 1), min(max(per_page, 1), 100)


def meta_halaman(halaman):
    return {"page": halaman.page, "per_page": halaman.per_page, "total": halaman.total,
            "pages": halaman.pages, "has_next": halaman.has_next, "has_prev": halaman.has_prev}


def produk_json(p):
    return {"id": p.id, "nama_produk": p.nama_produk, "merek": p.merek, "kategori": p.kategori,
            "kategori_id": p.kategori_id, "harga": str(p.harga),
            "harga_normal": str(p.harga_normal) if p.harga_normal is not None else None,
            "stok": p.stok, "deskripsi": p.deskripsi, "spesifikasi": p.spesifikasi,
            "garansi": p.garansi, "gambar": p.gambar,
            "created_at": p.created_at.isoformat() + "Z" if p.created_at else None,
            "updated_at": p.updated_at.isoformat() + "Z" if p.updated_at else None}


def kategori_json(k):
    return {"id": k.id, "nama": k.nama, "slug": k.slug, "ikon": k.ikon, "deskripsi": k.deskripsi,
            "urutan": k.urutan, "aktif": k.aktif, "jumlah_produk": k.produk_list.count()}


def keranjang_json(item):
    return {"id": item.id, "produk_id": item.produk_id, "nama_produk": item.produk.nama_produk,
            "harga": str(item.produk.harga), "jumlah": item.jumlah, "subtotal": str(item.subtotal),
            "stok": item.produk.stok}


def pesanan_json(p, detail=False):
    data = {"id": p.id, "kode": p.kode, "status": p.status, "label_status": p.label_status,
            "metode_pengiriman": p.metode_pengiriman, "metode_pembayaran": p.metode_pembayaran,
            "subtotal": str(p.subtotal), "diskon": str(p.diskon), "ongkir": str(p.ongkir),
            "total": str(p.total), "jumlah_barang": p.jumlah_barang,
            "created_at": p.created_at.isoformat() + "Z" if p.created_at else None}
    if detail:
        data["items"] = [{"id": i.id, "produk_id": i.produk_id, "nama_produk": i.nama_produk,
                          "merek": i.merek, "harga": str(i.harga), "jumlah": i.jumlah,
                          "subtotal": str(i.subtotal)} for i in p.items]
        data["nama_penerima"] = p.nama_penerima
        data["telepon"] = p.telepon
        data["kota"] = p.kota
        data["nomor_resi"] = p.nomor_resi
    return data


def csrf_token():
    return ok({"csrf_token": generate_csrf()})


def produk_list():
    page, per_page = pagination_args()
    q = request.args.get("q", "").strip()[:100]
    kategori = request.args.get("kategori", "").strip()[:50]
    merek = request.args.get("merek", "").strip()[:50]
    stmt = select(Produk)
    if q:
        pola = f"%{_escape_like(q)}%"
        stmt = stmt.where(or_(Produk.nama_produk.ilike(pola, escape="\\"),
                              Produk.merek.ilike(pola, escape="\\"),
                              Produk.kategori.ilike(pola, escape="\\")))
    if kategori:
        stmt = stmt.where(Produk.kategori == kategori)
    if merek:
        stmt = stmt.where(Produk.merek == merek)
    for nama, kolom, op in (("min", Produk.harga, ">="), ("max", Produk.harga, "<=")):
        nilai = request.args.get(nama, type=int)
        if nilai is not None:
            stmt = stmt.where(kolom >= nilai if op == ">=" else kolom <= nilai)
    urut = request.args.get("urut", "terbaru")
    stmt = stmt.order_by({"termurah": Produk.harga.asc(), "termahal": Produk.harga.desc(),
                          "nama": Produk.nama_produk.asc()}.get(urut, Produk.created_at.desc()), Produk.id.desc())
    halaman = db.paginate(stmt, page=page, per_page=per_page, error_out=False)
    return ok([produk_json(p) for p in halaman.items], meta=meta_halaman(halaman))


def produk_detail(produk_id):
    produk = db.session.get(Produk, produk_id)
    return ok(produk_json(produk)) if produk else error(404, "not_found", "Produk tidak ditemukan.")


def kategori_list():
    page, per_page = pagination_args()
    stmt = select(Kategori).where(Kategori.aktif.is_(True)).order_by(Kategori.urutan, Kategori.nama)
    halaman = db.paginate(stmt, page=page, per_page=per_page, error_out=False)
    return ok([kategori_json(k) for k in halaman.items], meta=meta_halaman(halaman))


def kategori_detail(kategori_id):
    kategori = db.session.get(Kategori, kategori_id)
    if not kategori or not kategori.aktif:
        return error(404, "not_found", "Kategori tidak ditemukan.")
    return ok(kategori_json(kategori))


def _izin(izin):
    if not g.user.punya_izin(izin):
        log_event("ACCESS_DENIED", logging.WARNING, user_id=g.user.id, username=g.user.username,
                  role=g.user.role, path=request.path, permission=izin, status="failure")
        return error(403, "forbidden", "Akses ditolak.")
    return None


def _validasi_kategori(data, kategori_id=None):
    errors = {}
    nama = str(data.get("nama") or "").strip()
    if not 2 <= len(nama) <= 50:
        errors["nama"] = "Nama kategori harus 2-50 karakter."
    elif Kategori.query.filter(db.func.lower(Kategori.nama) == nama.lower(), Kategori.id != kategori_id).first():
        errors["nama"] = "Nama kategori sudah dipakai."
    slug = str(data.get("slug") or "").strip()
    if slug and not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        errors["slug"] = "Slug tidak valid."
    urutan = data.get("urutan", 0)
    if not isinstance(urutan, int) or not 0 <= urutan <= 999:
        errors["urutan"] = "Urutan harus bilangan 0-999."
    return errors


def admin_kategori_create():
    if (tolak := _izin("kelola_produk")):
        return tolak
    data = body_json()
    if data is None:
        return error(400, "invalid_json", "Body JSON tidak valid.")
    if (errors := _validasi_kategori(data)):
        return error(422, "validation_error", "Data kategori tidak valid.", errors)
    kategori = Kategori(nama=data["nama"].strip(), slug=_slug_unik(data.get("slug") or buat_slug(data["nama"])),
                        ikon=str(data.get("ikon") or "grid")[:50], deskripsi=(data.get("deskripsi") or None),
                        urutan=data.get("urutan", 0), aktif=bool(data.get("aktif", True)))
    db.session.add(kategori)
    db.session.commit()
    log_event("CATEGORY_CREATE", user_id=g.user.id, category_id=kategori.id, name=kategori.nama, status="success")
    return ok(kategori_json(kategori), 201)


def admin_kategori_update(kategori_id):
    if (tolak := _izin("kelola_produk")):
        return tolak
    kategori = db.session.get(Kategori, kategori_id)
    if not kategori:
        return error(404, "not_found", "Kategori tidak ditemukan.")
    data = body_json()
    if data is None:
        return error(400, "invalid_json", "Body JSON tidak valid.")
    gabungan = {"nama": data.get("nama", kategori.nama), "slug": data.get("slug", kategori.slug),
                "urutan": data.get("urutan", kategori.urutan)}
    if (errors := _validasi_kategori(gabungan, kategori.id)):
        return error(422, "validation_error", "Data kategori tidak valid.", errors)
    nama_lama = kategori.nama
    kategori.nama = gabungan["nama"].strip()
    kategori.slug = _slug_unik(gabungan["slug"] or buat_slug(kategori.nama), kategori.id)
    kategori.ikon = str(data.get("ikon", kategori.ikon or "grid"))[:50]
    kategori.deskripsi = data.get("deskripsi", kategori.deskripsi)
    kategori.urutan = gabungan["urutan"]
    kategori.aktif = bool(data.get("aktif", kategori.aktif))
    if nama_lama != kategori.nama:
        Produk.query.filter_by(kategori_id=kategori.id).update({"kategori": kategori.nama})
    db.session.commit()
    log_event("CATEGORY_UPDATE", user_id=g.user.id, category_id=kategori.id, name=kategori.nama, status="success")
    return ok(kategori_json(kategori))


def admin_kategori_delete(kategori_id):
    if (tolak := _izin("kelola_produk")):
        return tolak
    kategori = db.session.get(Kategori, kategori_id)
    if not kategori:
        return error(404, "not_found", "Kategori tidak ditemukan.")
    if kategori.produk_list.count():
        return error(409, "conflict", "Kategori masih dipakai produk.")
    nama = kategori.nama
    db.session.delete(kategori)
    db.session.commit()
    log_event("CATEGORY_DELETE", logging.WARNING, user_id=g.user.id, category_id=kategori_id, name=nama, status="success")
    return ok({"deleted": True, "id": kategori_id})


def _decimal(nilai):
    try:
        return Decimal(str(nilai))
    except (InvalidOperation, ValueError):
        return None


def _validasi_produk(data, produk=None):
    errors = {}
    nama = str(data.get("nama_produk", produk.nama_produk if produk else "")).strip()
    merek = str(data.get("merek", produk.merek if produk else "")).strip()
    kategori_nama = str(data.get("kategori", produk.kategori if produk else "")).strip()
    harga = _decimal(data.get("harga", produk.harga if produk else None))
    stok = data.get("stok", produk.stok if produk else None)
    if not 3 <= len(nama) <= 100:
        errors["nama_produk"] = "Nama produk harus 3-100 karakter."
    if merek not in Produk.MEREK:
        errors["merek"] = "Merek tidak dikenal."
    kategori = Kategori.query.filter_by(nama=kategori_nama, aktif=True).first()
    if not kategori:
        errors["kategori"] = "Kategori aktif tidak ditemukan."
    if harga is None or not Decimal(1000) <= harga <= Decimal(999999999):
        errors["harga"] = "Harga harus antara 1000 dan 999999999."
    if not isinstance(stok, int) or not 0 <= stok <= 100000:
        errors["stok"] = "Stok harus bilangan 0-100000."
    gambar = str(data.get("gambar", produk.gambar if produk else "produk-demo.png"))
    if os.path.basename(gambar) != gambar or not gambar.lower().endswith((".jpg", ".jpeg", ".png")):
        errors["gambar"] = "Nama file gambar tidak valid."
    return errors, kategori, harga


def admin_produk_create():
    if (tolak := _izin("kelola_produk")):
        return tolak
    data = body_json()
    if data is None:
        return error(400, "invalid_json", "Body JSON tidak valid.")
    errors, kategori, harga = _validasi_produk(data)
    if errors:
        return error(422, "validation_error", "Data produk tidak valid.", errors)
    produk = Produk(nama_produk=data["nama_produk"].strip(), merek=data["merek"], kategori=kategori.nama,
                    kategori_id=kategori.id, harga=harga, harga_normal=_decimal(data.get("harga_normal")),
                    stok=data["stok"], deskripsi=data.get("deskripsi"), spesifikasi=data.get("spesifikasi"),
                    garansi=data.get("garansi"), gambar=data.get("gambar", "produk-demo.png"))
    db.session.add(produk)
    db.session.commit()
    log_event("PRODUCT_CREATE", user_id=g.user.id, product_id=produk.id, name=produk.nama_produk, status="success")
    return ok(produk_json(produk), 201)


def admin_produk_update(produk_id):
    if (tolak := _izin("kelola_produk")):
        return tolak
    produk = db.session.get(Produk, produk_id)
    if not produk:
        return error(404, "not_found", "Produk tidak ditemukan.")
    data = body_json()
    if data is None:
        return error(400, "invalid_json", "Body JSON tidak valid.")
    errors, kategori, harga = _validasi_produk(data, produk)
    if errors:
        return error(422, "validation_error", "Data produk tidak valid.", errors)
    produk.nama_produk = str(data.get("nama_produk", produk.nama_produk)).strip()
    produk.merek = data.get("merek", produk.merek)
    produk.kategori, produk.kategori_id = kategori.nama, kategori.id
    produk.harga, produk.stok = harga, data.get("stok", produk.stok)
    if "harga_normal" in data:
        produk.harga_normal = _decimal(data.get("harga_normal"))
    for field in ("deskripsi", "spesifikasi", "garansi", "gambar"):
        if field in data:
            setattr(produk, field, data[field])
    db.session.commit()
    log_event("PRODUCT_UPDATE", user_id=g.user.id, product_id=produk.id, name=produk.nama_produk, status="success")
    return ok(produk_json(produk))


def admin_produk_delete(produk_id):
    if (tolak := _izin("kelola_produk")):
        return tolak
    produk = db.session.get(Produk, produk_id)
    if not produk:
        return error(404, "not_found", "Produk tidak ditemukan.")
    nama = produk.nama_produk
    KeranjangItem.query.filter_by(produk_id=produk.id).delete()
    from models.pesanan import PesananItem
    PesananItem.query.filter_by(produk_id=produk.id).update({"produk_id": None})
    db.session.delete(produk)
    db.session.commit()
    log_event("PRODUCT_DELETE", logging.WARNING, user_id=g.user.id, product_id=produk_id, name=nama, status="success")
    return ok({"deleted": True, "id": produk_id})


def _pelanggan():
    if not g.user.punya_izin("belanja"):
        return error(403, "forbidden", "Akun ini tidak dapat berbelanja.")
    return None


def keranjang_list():
    if (tolak := _pelanggan()):
        return tolak
    items = KeranjangItem.query.filter_by(user_id=g.user.id).order_by(KeranjangItem.id).all()
    return ok({"items": [keranjang_json(i) for i in items],
               "subtotal": str(sum((i.subtotal for i in items), Decimal(0)))})


def keranjang_create():
    if (tolak := _pelanggan()):
        return tolak
    data = body_json() or {}
    produk = db.session.get(Produk, data.get("produk_id")) if isinstance(data.get("produk_id"), int) else None
    jumlah = data.get("jumlah", 1)
    if not produk:
        return error(404, "not_found", "Produk tidak ditemukan.")
    if not isinstance(jumlah, int) or jumlah < 1:
        return error(422, "validation_error", "Jumlah tidak valid.", {"jumlah": "Minimal 1."})
    if produk.stok == 0:
        return error(409, "conflict", "Stok produk habis.")
    item = KeranjangItem.query.filter_by(user_id=g.user.id, produk_id=produk.id).first()
    if item is None:
        item = KeranjangItem(user_id=g.user.id, produk_id=produk.id, jumlah=0)
        item.produk = produk
        db.session.add(item)
    item.jumlah = min(item.jumlah + jumlah, item.batas)
    db.session.commit()
    log_event("CART_UPDATE", user_id=g.user.id, product_id=produk.id, quantity=item.jumlah, status="success")
    return ok(keranjang_json(item), 201)


def keranjang_update(item_id):
    if (tolak := _pelanggan()):
        return tolak
    item = KeranjangItem.query.filter_by(id=item_id, user_id=g.user.id).first()
    if not item:
        return error(404, "not_found", "Item keranjang tidak ditemukan.")
    data = body_json() or {}
    jumlah = data.get("jumlah")
    if not isinstance(jumlah, int) or jumlah < 0:
        return error(422, "validation_error", "Jumlah tidak valid.", {"jumlah": "Minimal 0."})
    if jumlah == 0:
        db.session.delete(item)
        db.session.commit()
        return ok({"deleted": True, "id": item_id})
    item.jumlah = min(jumlah, max(item.batas, 1))
    db.session.commit()
    return ok(keranjang_json(item))


def keranjang_delete(item_id):
    if (tolak := _pelanggan()):
        return tolak
    item = KeranjangItem.query.filter_by(id=item_id, user_id=g.user.id).first()
    if not item:
        return error(404, "not_found", "Item keranjang tidak ditemukan.")
    db.session.delete(item)
    db.session.commit()
    return ok({"deleted": True, "id": item_id})


def pesanan_list():
    if (tolak := _pelanggan()):
        return tolak
    page, per_page = pagination_args()
    stmt = select(Pesanan).where(Pesanan.user_id == g.user.id).order_by(Pesanan.created_at.desc())
    halaman = db.paginate(stmt, page=page, per_page=per_page, error_out=False)
    return ok([pesanan_json(p) for p in halaman.items], meta=meta_halaman(halaman))


def pesanan_detail(kode):
    if (tolak := _pelanggan()):
        return tolak
    pesanan = Pesanan.query.filter_by(kode=kode, user_id=g.user.id).first()
    return ok(pesanan_json(pesanan, detail=True)) if pesanan else error(404, "not_found", "Pesanan tidak ditemukan.")


def profil():
    return ok({"id": g.user.id, "username": g.user.username, "nama_lengkap": g.user.nama_lengkap,
               "email": g.user.email, "role": g.user.role, "telepon": g.user.telepon,
               "email_terverifikasi": g.user.email_terverifikasi})


def profil_update():
    data = body_json()
    if data is None:
        return error(400, "invalid_json", "Body JSON tidak valid.")
    nama = str(data.get("nama_lengkap", g.user.nama_lengkap)).strip()
    telepon = data.get("telepon", g.user.telepon)
    if not 3 <= len(nama) <= 100:
        return error(422, "validation_error", "Profil tidak valid.", {"nama_lengkap": "Harus 3-100 karakter."})
    if telepon is not None and (not isinstance(telepon, str) or len(telepon) > 20):
        return error(422, "validation_error", "Profil tidak valid.", {"telepon": "Maksimal 20 karakter."})
    g.user.nama_lengkap, g.user.telepon = nama, telepon
    db.session.commit()
    log_event("PROFILE_UPDATE", user_id=g.user.id, username=g.user.username, status="success")
    return profil()


def admin_ringkasan():
    if (tolak := _izin("panel")):
        return tolak
    return ok({"produk": Produk.query.count(), "kategori": Kategori.query.count(),
               "pesanan": Pesanan.query.count(), "pengguna": User.query.count(),
               "perlu_verifikasi": Pesanan.query.filter_by(status=Pesanan.MENUNGGU_VERIFIKASI).count()})


def admin_pesanan_list():
    if (tolak := _izin("kelola_pesanan")):
        return tolak
    page, per_page = pagination_args()
    stmt = select(Pesanan).order_by(Pesanan.created_at.desc())
    if status := request.args.get("status"):
        if status not in Pesanan.LABEL_STATUS:
            return error(422, "validation_error", "Status tidak valid.", {"status": "Status tidak dikenal."})
        stmt = stmt.where(Pesanan.status == status)
    halaman = db.paginate(stmt, page=page, per_page=per_page, error_out=False)
    return ok([pesanan_json(p) for p in halaman.items], meta=meta_halaman(halaman))
