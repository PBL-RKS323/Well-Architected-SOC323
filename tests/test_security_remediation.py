import io
import os
import re

from conftest import CUSTOMER_PASSWORD, PNG_BYTES, buat_app, login, read_log, tutup_app
from controllers.google_controller import oauth
from helpers.email import mail
from helpers.image_security import upload_secure_image
from helpers.security_logger import ambil_aktivitas_keamanan
from models import db
from models.user import User
from werkzeug.datastructures import FileStorage

EMAIL_AKTIF = {"MAIL_USERNAME": "toko.pbl@gmail.com", "MAIL_PASSWORD": "app-password-uji",
               "MAIL_DEFAULT_SENDER": ("Elektronik Store", "toko.pbl@gmail.com")}
GOOGLE = {"GOOGLE_CLIENT_ID": "id-uji.apps.googleusercontent.com", "GOOGLE_CLIENT_SECRET": "rahasia-uji"}


def _user(app, email):
    with app.app_context():
        u = User.query.filter_by(email=email).one()
        db.session.expunge(u)
        return u


def _google(monkeypatch, email, sub="g-uji"):
    monkeypatch.setattr(oauth.google, "authorize_access_token",
                        lambda **kwargs: {"userinfo": {"sub": sub, "email": email, "email_verified": True}})


def test_google_tidak_menyambung_akun_belum_terverifikasi(tmp_path, monkeypatch):
    app = buat_app(tmp_path, **GOOGLE)
    try:
        with app.app_context():
            u = User(username="korban", nama_lengkap="Korban Uji", email="korban@gmail.com",
                     role=User.ROLE_CUSTOMER, email_terverifikasi=False)
            u.set_password("Penyerang123!")
            db.session.add(u)
            db.session.commit()
        _google(monkeypatch, "korban@gmail.com")
        c = app.test_client()
        c.get("/login/google/callback")
        assert c.get("/profil").status_code == 302
        assert _user(app, "korban@gmail.com").google_sub is None
    finally:
        tutup_app(app)


def test_google_menyambung_akun_terverifikasi_mencabut_password_lama(tmp_path, monkeypatch):
    app = buat_app(tmp_path, **GOOGLE)
    try:
        _google(monkeypatch, "budi@tokoelektronik.id", "g-budi")
        c = app.test_client()
        c.get("/login/google/callback")
        assert c.get("/profil").status_code == 200
        u = _user(app, "budi@tokoelektronik.id")
        assert u.google_sub == "g-budi"
        assert not u.check_password(CUSTOMER_PASSWORD)
    finally:
        tutup_app(app)


def test_ganti_email_wajib_otp_email_baru(tmp_path):
    app = buat_app(tmp_path, **EMAIL_AKTIF)
    try:
        with mail.record_messages() as kotak:
            c = app.test_client()
            login(c, "budi@tokoelektronik.id", CUSTOMER_PASSWORD)
            resp = c.post("/pengaturan/email", data={
                "email-email_baru": "budi.baru@tokoelektronik.id",
                "email-password_sekarang": CUSTOMER_PASSWORD,
            })
            assert resp.headers["Location"].endswith("/pengaturan/email/verifikasi")
            assert _user(app, "budi@tokoelektronik.id").email == "budi@tokoelektronik.id"
            assert kotak[-1].recipients == ["budi.baru@tokoelektronik.id"]
            kode = re.search(r"\b(\d{6})\b", kotak[-1].body).group(1)
            c.post("/pengaturan/email/verifikasi", data={"kode": kode})
            assert _user(app, "budi.baru@tokoelektronik.id").email_terverifikasi
    finally:
        tutup_app(app)


def test_rate_limit_login_per_ip(tmp_path):
    app = buat_app(tmp_path, RATE_LIMIT_LOGIN_MAX_FAILURES=3, RATE_LIMIT_BASE_DELAY_SECONDS=60)
    try:
        c = app.test_client()
        for _ in range(3):
            login(c, "budi@tokoelektronik.id", "SalahBanget1!")
        resp = login(c, "budi@tokoelektronik.id", CUSTOMER_PASSWORD)
        assert resp.status_code == 429
        assert resp.headers.get("Retry-After")
    finally:
        tutup_app(app)


def test_upload_polyglot_diencode_ulang(tmp_path):
    payload = PNG_BYTES + b"<script>alert(1)</script>"
    file_data = FileStorage(stream=io.BytesIO(payload), filename="bukti.png", content_type="image/png")
    nama = upload_secure_image(file_data, str(tmp_path))
    assert nama and nama.endswith(".png")
    isi = open(os.path.join(tmp_path, nama), "rb").read()
    assert b"<script>" not in isi


def test_log_status_user_id_dan_parser_persis(client, app):
    login(client, "budi@tokoelektronik.id", "SalahBanget1!")
    log = read_log(app)
    assert "FAILED_LOGIN" in log and "status=failure" in log and "user_id=" in log
    with app.app_context():
        hasil = ambil_aktivitas_keamanan(999999, email="budi@tokoelektronik.id")
    assert hasil and hasil[0]["status"] == "failure"


def test_register_duplikat_tidak_membocorkan_email(client):
    data = {"nama_lengkap": "Budi Dua", "setuju": "y", "email": "budi@tokoelektronik.id",
            "password": "Rahasia123!", "confirm_password": "Rahasia123!"}
    resp = client.post("/register", data=data)
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/login")
