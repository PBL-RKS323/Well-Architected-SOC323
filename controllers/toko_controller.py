from flask import render_template, request, current_app, g
from sqlalchemy import case, or_, select

from forms.ulasan_form import UlasanForm
from helpers.katalog_contoh import baca_katalog
from models import db
from models.faq import Faq
from models.kategori import Kategori
from models.keranjang import KeranjangItem
from models.produk import Produk
from models.ulasan import Ulasan

PER_HALAMAN = 12
URUTAN = {
    "terbaru": ("Terbaru", Produk.created_at.desc()),
    "termurah": ("Harga terendah", Produk.harga.asc()),
    "termahal": ("Harga tertinggi", Produk.harga.desc()),
    "nama": ("Nama A-Z", Produk.nama_produk.asc()),
}


def _angka(nilai):
    """Mengubah input harga dari URL menjadi angka bulat, atau None jika tidak valid."""
    nilai = (nilai or "").replace(".", "").strip()
    if nilai.isdigit() and len(nilai) <= 10:
        return int(nilai)
    return None


def _escape_like(teks):
    """Karakter % dan _ dari pengguna diperlakukan sebagai teks biasa, bukan wildcard."""
    return teks.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


MAKS_PRODUK_UNGULAN = 4


def beranda():
    """Halaman utama: produk unggulan, kategori, produk per ekosistem brand, dan FAQ"""
    # Produk unggulan: tandai `is_featured` (diurutkan peringkat terlaris); jika belum ada,
    # pakai diskon terbesar seperti sebelumnya. Maksimal 4 slide hero carousel.
    unggulan = (Produk.query.filter(Produk.stok > 0, Produk.is_featured.is_(True))
                .order_by(Produk.best_seller_rank.is_(None), Produk.best_seller_rank.asc(),
                          Produk.created_at.desc()).limit(MAKS_PRODUK_UNGULAN).all())
    if not unggulan:
        diskon = case((Produk.harga_normal > Produk.harga, (Produk.harga_normal - Produk.harga) / Produk.harga_normal),
                      else_=0)
        # Carousel: maksimal 4 produk tersedia dengan diskon terbesar (atau terbaru jika tidak ada diskon)
        unggulan = (Produk.query.filter(Produk.stok > 0)
                    .order_by(diskon.desc(), Produk.created_at.desc()).limit(MAKS_PRODUK_UNGULAN).all())

    ekosistem = []
    for merek in Produk.MEREK:
        items = (Produk.query.filter_by(merek=merek)
                 .order_by(Produk.created_at.desc()).limit(8).all())
        if items:
            ekosistem.append((merek, items))

    kategori_list = [k.nama for k in Kategori.query.filter_by(aktif=True).order_by(Kategori.urutan).all()] or Produk.KATEGORI
    faq_list = Faq.query.filter_by(aktif=True).order_by(Faq.urutan, Faq.id).all()
    return render_template("toko/beranda.html", unggulan=unggulan, ekosistem=ekosistem,
                           kategori_list=kategori_list, faq_list=faq_list)


def jelajah():
    """Semua produk dengan pencarian, filter, urutan, dan halaman"""
    q = request.args.get("q", "").strip()[:100]
    kategori_list = [k.nama for k in Kategori.query.filter_by(aktif=True).order_by(Kategori.urutan).all()] or Produk.KATEGORI
    # Merek yang bisa difilter hanya yang benar-benar ada di katalog (mis. RKSWATCH), bukan seluruh daftar merek lama
    merek_db = [m for (m,) in db.session.query(Produk.merek).distinct().order_by(Produk.merek).all()]
    merek_list = merek_db or Produk.MEREK
    kategori = request.args.get("kategori", "")
    kategori = kategori if kategori in kategori_list else ""
    merek = request.args.get("merek", "")
    merek = merek if merek in merek_list else ""
    harga_min = _angka(request.args.get("min"))
    harga_max = _angka(request.args.get("max"))
    urut = request.args.get("urut", "terbaru")
    urut = urut if urut in URUTAN else "terbaru"
    promo = request.args.get("promo", "").strip().lower() in ("1", "true", "yes")
    pesan_filter = ""
    if harga_min is not None and harga_max is not None and harga_min > harga_max:
        pesan_filter = "Harga minimum lebih besar dari harga maksimum. Periksa kembali rentang harga."

    stmt = select(Produk)
    if q:
        pola = f"%{_escape_like(q)}%"
        stmt = stmt.where(or_(Produk.nama_produk.ilike(pola, escape="\\"),
                              Produk.merek.ilike(pola, escape="\\"),
                              Produk.kategori.ilike(pola, escape="\\"),
                              Produk.deskripsi.ilike(pola, escape="\\")))
    if kategori:
        stmt = stmt.where(Produk.kategori == kategori)
    if merek:
        stmt = stmt.where(Produk.merek == merek)
    if harga_min is not None:
        stmt = stmt.where(Produk.harga >= harga_min)
    if harga_max is not None:
        stmt = stmt.where(Produk.harga <= harga_max)
    if promo:
        stmt = stmt.where(Produk.harga_normal > Produk.harga)
    stmt = stmt.order_by(URUTAN[urut][1], Produk.id.desc())

    halaman = db.paginate(stmt, page=request.args.get("page", 1, type=int), per_page=PER_HALAMAN,
                          error_out=False)

    filter_aktif = {"q": q, "kategori": kategori, "merek": merek, "min": harga_min, "max": harga_max, "promo": "1" if promo else ""}
    args_dasar = {k: v for k, v in filter_aktif.items() if v not in ("", None)}
    if urut != "terbaru":
        args_dasar["urut"] = urut
    jumlah_filter = sum(1 for k in ("kategori", "merek", "min", "max", "promo") if k in args_dasar)

    return render_template(
        "toko/jelajah.html", halaman=halaman, f=filter_aktif, urut=urut, urutan=URUTAN,
        args_dasar=args_dasar, jumlah_filter=jumlah_filter,
        kategori_list=kategori_list, merek_list=merek_list, pesan_filter=pesan_filter,
    )


def detail(produk_id, ulasan_form=None):
    produk = db.get_or_404(Produk, produk_id)
    terkait = (Produk.query.filter(Produk.merek == produk.merek, Produk.id != produk.id)
               .order_by(Produk.created_at.desc()).limit(4).all())

    # Ulasan: terbaru dulu, sebagian saja kecuali pengunjung memilih "lihat semua"
    semua_ulasan = request.args.get("ulasan") == "semua"
    query_ulasan = Ulasan.query.filter_by(produk_id=produk.id).order_by(Ulasan.created_at.desc())
    daftar_ulasan = query_ulasan.all() if semua_ulasan else query_ulasan.limit(Ulasan.TAMPIL_AWAL).all()

    # Form hanya untuk pembeli yang pesanannya sudah selesai; ulasan lama otomatis terisi untuk diubah
    ulasan_saya, boleh_ulas = None, False
    if g.user is not None and g.user.punya_izin("belanja"):
        ulasan_saya = Ulasan.query.filter_by(produk_id=produk.id, user_id=g.user.id).first()
        boleh_ulas = Ulasan.boleh_mengulas(g.user, produk.id)
    if ulasan_form is None and boleh_ulas:
        ulasan_form = UlasanForm(formdata=None, obj=ulasan_saya)

    return render_template("toko/detail.html", produk=produk, terkait=terkait,
                           maks_per_produk=KeranjangItem.MAKS_PER_PRODUK,
                           ringkasan_ulasan=Ulasan.ringkasan(produk.id), daftar_ulasan=daftar_ulasan,
                           semua_ulasan=semua_ulasan, ulasan_saya=ulasan_saya, boleh_ulas=boleh_ulas,
                           ulasan_form=ulasan_form)


def kredit_foto():
    """Sumber & lisensi foto katalog contoh (wajib untuk foto berlisensi Creative Commons)."""
    return render_template("toko/kredit_foto.html", katalog=baca_katalog(current_app))


def syarat_ketentuan():
    return render_template("toko/syarat_ketentuan.html")


def tentang():
    return render_template("toko/tentang.html")


def bantuan():
    return render_template("toko/bantuan.html")


def privasi():
    return render_template("toko/privasi.html")
