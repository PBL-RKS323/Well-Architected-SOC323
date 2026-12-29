import os

from flask_wtf import FlaskForm
from wtforms import StringField, DecimalField, IntegerField, TextAreaField, FileField, SelectField, SubmitField, BooleanField
from wtforms.validators import DataRequired, InputRequired, Length, NumberRange, Optional, ValidationError, Regexp

from forms.auth_form import KLIEN_MAKS_2MB
from models.kategori import Kategori
from models.produk import Produk

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
MAKS_BARIS_SPESIFIKASI = 30


class FormProduk(FlaskForm):
    nama_produk = StringField("Nama Produk", validators=[
        DataRequired(message="Nama produk wajib diisi!"),
        Length(min=3, max=100, message="Nama produk harus di antara 3 hingga 100 karakter."),
    ])
    merek = SelectField("Merek", choices=[(m, m) for m in Produk.MEREK],
                        validators=[DataRequired(message="Merek wajib dipilih!")])
    kategori = SelectField("Kategori", choices=[],
                           validators=[DataRequired(message="Kategori wajib dipilih!")])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        aktif = [k.nama for k in Kategori.query.filter_by(aktif=True).order_by(Kategori.urutan, Kategori.nama).all()]
        pilihan = aktif or Produk.KATEGORI
        if self.kategori.data and self.kategori.data not in pilihan:
            pilihan = [self.kategori.data] + pilihan
        self.kategori.choices = [(k, k) for k in pilihan]
    harga = DecimalField("Harga (Rp)", places=2, validators=[
        DataRequired(message="Harga wajib diisi dengan angka!"),
        NumberRange(min=1000, max=999_999_999, message="Harga harus antara Rp 1.000 dan Rp 999.999.999"),
    ])
    harga_normal = DecimalField("Harga Normal / Sebelum Diskon (opsional)", places=2, validators=[
        Optional(),
        NumberRange(min=1000, max=999_999_999, message="Harga normal harus antara Rp 1.000 dan Rp 999.999.999"),
    ])
    stok = IntegerField("Stok", validators=[
        InputRequired(message="Stok wajib diisi!"),
        NumberRange(min=0, max=100_000, message="Stok harus antara 0 dan 100.000"),
    ])
    deskripsi = TextAreaField("Deskripsi", validators=[
        Length(max=1000, message="Deskripsi tidak boleh melebihi 1000 karakter."),
    ])
    spesifikasi = TextAreaField("Spesifikasi (opsional)", validators=[
        Length(max=2000, message="Spesifikasi tidak boleh melebihi 2000 karakter."),
    ])
    garansi = StringField("Garansi (opsional)", validators=[
        Optional(),
        Length(max=100, message="Keterangan garansi maksimal 100 karakter."),
    ])
    # --- Kolom katalog RKSWATCH (opsional) ---
    slug = StringField("Slug URL (opsional)", validators=[
        Optional(),
        Length(max=120, message="Slug maksimal 120 karakter."),
        Regexp(r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
               message="Slug hanya huruf kecil, angka, dan tanda hubung (mis. rkswatch-active-s1)."),
    ])
    sku = StringField("SKU (opsional)", validators=[
        Optional(),
        Length(max=50, message="SKU maksimal 50 karakter."),
        Regexp(r"^[A-Za-z0-9_-]+$", message="SKU hanya huruf, angka, tanda hubung, dan garis bawah."),
    ])
    badge = StringField("Badge (opsional)", validators=[
        Optional(),
        Length(max=40, message="Badge maksimal 40 karakter."),
    ])
    spec_short = StringField("Ringkasan singkat (opsional)", validators=[
        Optional(),
        Length(max=255, message="Ringkasan singkat maksimal 255 karakter."),
    ])
    is_featured = BooleanField("Produk unggulan (tampil di hero beranda)")
    is_new = BooleanField("Produk baru")
    best_seller_rank = IntegerField("Peringkat terlaris (opsional)", validators=[
        Optional(),
        NumberRange(min=1, max=1000, message="Peringkat terlaris harus antara 1 dan 1000."),
    ])
    gambar = FileField("Foto Produk (JPG/PNG, maks. 2 MB)", render_kw=KLIEN_MAKS_2MB)
    submit = SubmitField("Simpan")

    def validate_harga_normal(self, field):
        if field.data is not None and self.harga.data is not None and field.data <= self.harga.data:
            raise ValidationError("Harga normal harus lebih tinggi dari harga jual (atau kosongkan jika tidak diskon).")

    def validate_spesifikasi(self, field):
        baris = [b for b in (field.data or "").splitlines() if b.strip()]
        if len(baris) > MAKS_BARIS_SPESIFIKASI:
            raise ValidationError(f"Spesifikasi maksimal {MAKS_BARIS_SPESIFIKASI} baris.")
        if any(len(b.strip()) > 150 for b in baris):
            raise ValidationError("Setiap baris spesifikasi maksimal 150 karakter.")

    # Validasi lapis pertama: ekstensi nama file. Lapis kedua (isi biner) ada di helpers/image_security.py
    def validate_gambar(self, field):
        if field.data and getattr(field.data, "filename", ""):
            ext = os.path.splitext(field.data.filename)[1].lower().lstrip(".")
            if ext not in ALLOWED_EXTENSIONS:
                raise ValidationError("Ekstensi file ditolak! Hanya menerima .jpg, .jpeg, .png")
