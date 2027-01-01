"""Seed katalog RKSWATCH (seed/katalog_rkswatch.json): 4 kategori, 21 produk, varian, FAQ."""
import json
import os

from werkzeug.datastructures import FileStorage

from helpers.image_security import upload_secure_image
from models import db
from models.faq import Faq
from models.kategori import Kategori
from models.produk import Produk
from models.produk_galeri import ProdukGaleri
from models.produk_highlight import ProdukHighlight
from models.produk_ukuran import ProdukUkuran
from models.produk_warna import ProdukWarna
from models.produk_warna_galeri import ProdukWarnaGaleri


def path_katalog_rkswatch(app):
    return os.path.join(app.root_path, "seed", "katalog_rkswatch.json")


def baca_katalog_rkswatch(app):
    with open(path_katalog_rkswatch(app), encoding="utf-8") as f:
        return json.load(f)


def _salin_foto(app, src_rel):
    """Foto dari static/images/rkswatch/... divalidasi (magic byte, ukuran, pixel) lalu disimpan
    dengan nama acak di UPLOAD_FOLDER, sama seperti upload produk oleh admin."""
    path = os.path.join(app.root_path, "static", src_rel)
    with open(path, "rb") as f:
        nama_file = upload_secure_image(FileStorage(f, filename=os.path.basename(path)),
                                        app.config["UPLOAD_FOLDER"])
    if not nama_file:
        raise ValueError(f"Foto {src_rel} ditolak validasi gambar.")
    return nama_file


def isi_katalog_rkswatch(app):
    """Menambahkan kategori, produk, varian, dan FAQ RKSWATCH yang belum ada (idempoten).

    Produk dicek dari `slug`; FAQ dari teks `pertanyaan`. Data produk yang sudah ada tidak ditimpa;
    jawaban & urutan FAQ yang sudah ada diselaraskan dengan seed. Mengembalikan dict jumlah item
    yang ditambahkan.
    """
    data = baca_katalog_rkswatch(app)
    kat_dibuat = produk_dibuat = faq_dibuat = 0
    kat_by_slug = {}

    for c in data["kategori"]:
        kat = Kategori.query.filter_by(slug=c["slug"]).first()
        if kat is None:
            kat = Kategori(slug=c["slug"], nama=c["nama"], aktif=True)
            db.session.add(kat)
            kat_dibuat += 1
        kat.nama = c["nama"]
        kat.ikon = c.get("ikon") or "watch"
        kat.deskripsi = c.get("deskripsi")
        kat.deskripsi_singkat = c.get("deskripsi_singkat")
        kat.gambar = c.get("gambar")
        kat.urutan = c.get("urutan", 0)
        kat.aktif = True
        db.session.flush()
        kat_by_slug[c["slug"]] = kat

    for p in data["produk"]:
        if Produk.query.filter_by(slug=p["slug"]).first():
            continue
        kat = kat_by_slug.get(p.get("kategori_slug"))
        produk = Produk(
            nama_produk=p["nama_produk"], merek=p["merek"], kategori=p["kategori"],
            kategori_id=kat.id if kat else None, harga=p["harga"], stok=p["stok"],
            deskripsi=p.get("deskripsi"), spesifikasi="\n".join(p.get("spesifikasi") or []) or None,
            garansi=p.get("garansi"), gambar=_salin_foto(app, p["foto"]),
            slug=p["slug"], sku=p.get("sku"), badge=p.get("badge"), spec_short=p.get("spec_short"),
            is_featured=bool(p.get("is_featured")), is_new=bool(p.get("is_new")),
            best_seller_rank=p.get("best_seller_rank"),
        )
        for g in p.get("galeri") or []:
            produk.galeri_list.append(ProdukGaleri(
                src=g["src"], label=g.get("label"), urutan=g.get("urutan", 0)))
        for w in p.get("warna") or []:
            warna = ProdukWarna(
                nama=w["nama"], kode_warna=w.get("kode_warna"), gambar=w.get("gambar"),
                urutan=w.get("urutan", 0))
            for g in w.get("galeri") or []:
                warna.galeri_list.append(ProdukWarnaGaleri(
                    src=g["src"], label=g.get("label"), urutan=g.get("urutan", 0)))
            produk.warna_list.append(warna)
        for i, nama in enumerate(p.get("ukuran") or [], 1):
            produk.ukuran_list.append(ProdukUkuran(nama=nama, urutan=i))
        for i, teks in enumerate(p.get("highlight") or [], 1):
            produk.highlight_list.append(ProdukHighlight(teks=teks, urutan=i))
        db.session.add(produk)
        produk_dibuat += 1

    for f in data.get("faq") or []:
        faq = Faq.query.filter_by(pertanyaan=f["pertanyaan"]).first()
        if faq is not None:
            # Teks jawaban & urutan diselaraskan dengan seed (mis. perbaikan redaksi),
            # tanpa mengubah pertanyaan agar tidak membuat entri ganda.
            faq.jawaban = f["jawaban"]
            faq.urutan = f.get("urutan", faq.urutan)
            faq.aktif = True
            continue
        db.session.add(Faq(pertanyaan=f["pertanyaan"], jawaban=f["jawaban"], urutan=f.get("urutan", 0)))
        faq_dibuat += 1

    db.session.commit()
    return {"kategori": kat_dibuat, "produk": produk_dibuat, "faq": faq_dibuat}
