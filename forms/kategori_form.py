from flask_wtf import FlaskForm
from wtforms import BooleanField, IntegerField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional, Regexp


class KategoriForm(FlaskForm):
    nama = StringField("Nama Kategori", validators=[
        DataRequired(message="Nama kategori wajib diisi."),
        Length(min=2, max=50, message="Nama kategori harus 2-50 karakter."),
    ])
    slug = StringField("Slug", validators=[
        Optional(), Length(max=60),
        Regexp(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", message="Slug hanya huruf kecil, angka, dan tanda hubung."),
    ])
    ikon = StringField("Ikon", validators=[Optional(), Length(max=50)])
    deskripsi = TextAreaField("Deskripsi", validators=[Optional(), Length(max=255)])
    urutan = IntegerField("Urutan", default=0, validators=[NumberRange(min=0, max=999)])
    aktif = BooleanField("Aktif", default=True)
    submit = SubmitField("Simpan Kategori")
