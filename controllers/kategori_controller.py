import logging
import re
import unicodedata

from flask import flash, g, redirect, render_template, request, url_for
from sqlalchemy import select

from forms.kategori_form import KategoriForm
from helpers.security_logger import log_event
from middlewares.auth_middleware import izin_required
from models import db
from models.kategori import Kategori
from models.produk import Produk


def buat_slug(nama):
    teks = unicodedata.normalize("NFKD", nama).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", teks).strip("-")[:60] or "kategori"


def _slug_unik(slug, kategori_id=None):
    dasar, calon, nomor = slug, slug, 2
    while Kategori.query.filter(Kategori.slug == calon, Kategori.id != kategori_id).first():
        calon = f"{dasar}-{nomor}"
        nomor += 1
    return calon


def _validasi_unik(form, kategori_id=None):
    nama = form.nama.data.strip()
    bentrok = Kategori.query.filter(db.func.lower(Kategori.nama) == nama.lower(),
                                    Kategori.id != kategori_id).first()
    if bentrok:
        form.nama.errors.append("Nama kategori sudah dipakai.")
        return False
    return True


def _isi(kategori, form):
    nama_lama = kategori.nama
    kategori.nama = form.nama.data.strip()
    kategori.slug = _slug_unik(form.slug.data.strip() or buat_slug(kategori.nama), kategori.id)
    kategori.ikon = (form.ikon.data or "grid").strip() or "grid"
    kategori.deskripsi = (form.deskripsi.data or "").strip() or None
    kategori.urutan = form.urutan.data or 0
    kategori.aktif = bool(form.aktif.data)
    if kategori.id and nama_lama != kategori.nama:
        Produk.query.filter_by(kategori_id=kategori.id).update({"kategori": kategori.nama})


@izin_required("kelola_produk")
def index():
    q = request.args.get("q", "").strip()[:100]
    stmt = select(Kategori).order_by(Kategori.urutan, Kategori.nama)
    if q:
        stmt = stmt.where(Kategori.nama.ilike(f"%{q}%"))
    halaman = db.paginate(stmt, page=request.args.get("page", 1, type=int), per_page=20, error_out=False)
    jumlah = {k.id: k.produk_list.count() for k in halaman.items}
    return render_template("admin/kategori/index.html", halaman=halaman, kategori_list=halaman.items,
                           jumlah_produk=jumlah, q=q)


@izin_required("kelola_produk")
def create():
    form = KategoriForm()
    if form.validate_on_submit() and _validasi_unik(form):
        kategori = Kategori()
        _isi(kategori, form)
        db.session.add(kategori)
        db.session.commit()
        log_event("CATEGORY_CREATE", user_id=g.user.id, category_id=kategori.id, name=kategori.nama)
        flash("Kategori berhasil ditambahkan.", "success")
        return redirect(url_for("admin.kategori"))
    return render_template("admin/kategori/form.html", form=form, mode="tambah")


@izin_required("kelola_produk")
def edit(kategori_id):
    kategori = db.get_or_404(Kategori, kategori_id)
    form = KategoriForm(obj=kategori)
    if form.validate_on_submit() and _validasi_unik(form, kategori.id):
        _isi(kategori, form)
        db.session.commit()
        log_event("CATEGORY_UPDATE", user_id=g.user.id, category_id=kategori.id, name=kategori.nama)
        flash("Kategori berhasil diperbarui.", "success")
        return redirect(url_for("admin.kategori"))
    return render_template("admin/kategori/form.html", form=form, mode="edit", kategori=kategori)


@izin_required("kelola_produk")
def destroy(kategori_id):
    kategori = db.get_or_404(Kategori, kategori_id)
    if kategori.produk_list.count():
        flash("Kategori masih dipakai produk. Pindahkan produk atau nonaktifkan kategori.", "warning")
        return redirect(url_for("admin.kategori"))
    nama = kategori.nama
    db.session.delete(kategori)
    db.session.commit()
    log_event("CATEGORY_DELETE", logging.WARNING, user_id=g.user.id, category_id=kategori_id, name=nama)
    flash("Kategori berhasil dihapus.", "success")
    return redirect(url_for("admin.kategori"))
