# Deploy RKSWATCH ke VM DMZ (d1)

Panduan ini untuk environment SOC lab PBL RKS323 (lihat `docs/zona-subnet.md`), bukan server OCI lama
(untuk yang lama lihat `docs/DEPLOY.md`).

| Komponen | Lokasi |
|---|---|
| Aplikasi web | VM **d1** (DMZ, `192.168.10.10`, subnet `192.168.10.0/27`) |
| Kode | `/opt/rkswatch` (branch `development`, repo GitHub) |
| Database | VM **db1** DB Primary (`192.168.60.10:5432`, subnet `192.168.60.0/28`), DB `appdb`, user `appuser` |
| Gunicorn | `127.0.0.1:8100` (systemd service `rkswatch`, file `deploy/rkswatch.service`) |
| Nginx | port 80, reverse proxy ke `127.0.0.1:8100` + menyajikan `/static/` |
| Log keamanan | `/opt/rkswatch/logs/security.log` (dibaca Wazuh agent) |
| Bukti bayar | `/opt/rkswatch/instance/bukti_bayar/` (tidak dilayani Nginx) |

File konfigurasi siap pakai ada di folder `deploy/`:
- `deploy/rkswatch.service` → `/etc/systemd/system/rkswatch.service`
- `deploy/nginx-rkswatch.conf` → `/etc/nginx/sites-available/rkswatch`
- `deploy/logrotate-rkswatch` → `/etc/logrotate.d/rkswatch`

## 1. Prasyarat di db1 (DB Primary)

- PostgreSQL hidup: `sudo systemctl start postgresql` lalu `pg_isready` → `accepting connections`.
- Role `appuser` dan database `appdb` (owner `appuser`) sudah ada.
- `pg_hba.conf` sudah mengizinkan DMZ, contoh baris:
  ```text
  host    appdb    appuser    192.168.10.0/27    scram-sha-256
  ```
  lalu `sudo systemctl reload postgresql`.
- Di OPNsense (r1), rule firewall **Z01-DMZ → Z06-DB Primary, TCP 5432 = Allow**.
- Dari d1 harus berhasil:
  ```bash
  nc -zv 192.168.60.10 5432
  ```

## 2. Siapkan kode & venv di d1

```bash
sudo apt update && sudo apt install -y git python3-venv python3-pip nginx
sudo mkdir -p /opt/rkswatch && sudo chown $USER:$USER /opt/rkswatch
git clone https://github.com/PBL-RKS323/Well-Architected-SOC323.git /opt/rkswatch
cd /opt/rkswatch
git checkout development
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## 3. Buat `.env` di `/opt/rkswatch/.env`

```ini
SECRET_KEY=<hasil: python3 -c "import secrets; print(secrets.token_hex(32))">
DATABASE_URL=postgresql+psycopg2://appuser:PASSWORD_DB@192.168.60.10:5432/appdb
APP_ENV=development
APP_NAME=RKSWATCH
TRUST_PROXY=1
SESSION_COOKIE_SECURE=0
DEMO_MODE=1
```

Catatan:
- Karakter khusus pada password wajib di-URL-encode di `DATABASE_URL` (contoh `#` → `%23`, `@` → `%40`).
  Di file `.env` lokal di db1, password ditulis apa adanya.
- Untuk akses awal lewat HTTP LAN pakai `APP_ENV=development`. Setelah diakses lewat HTTPS
  (Cloudflare Tunnel), ganti ke `APP_ENV=production` dan `SESSION_COOKIE_SECURE=1` — aplikasi
  menolak start di `production` bila cookie secure belum aktif.
- `.env` jangan di-commit (sudah ada di `.gitignore`); jaga izin `chmod 600 .env`.

## 4. Migrasi & isi data awal

```bash
cd /opt/rkswatch
.venv/bin/flask --app app db upgrade
.venv/bin/flask seed-rkswatch
.venv/bin/flask seed-admin
```

- `db upgrade` membuat/menyelaraskan semua tabel di `appdb`.
- `seed-rkswatch` idempoten: mengisi 4 kategori, 21 produk RKSWATCH (beserta varian, galeri, highlight),
  dan 5 FAQ; aman dijalankan ulang.
- `seed-admin` membuat akun admin pertama (ikuti prompt). Gunakan email berformat valid
  (mis. `admin@rkswatch.id`), bukan `.local`/`.test`, karena email divalidasi.

## 5. Jalankan Gunicorn sebagai service

```bash
cd /opt/rkswatch
sudo cp deploy/rkswatch.service /etc/systemd/system/rkswatch.service
sudo nano /etc/systemd/system/rkswatch.service   # ganti User= dan Group= sesuai `whoami`
sudo systemctl daemon-reload
sudo systemctl enable --now rkswatch
curl -I http://127.0.0.1:8100
```

Harus menjawab `HTTP/1.1 200` (atau `302`). Cek kesiapan DB:

```bash
curl -s http://127.0.0.1:8100/readyz     # {"status":"ready"}
```

Jika `ReadWritePaths` gagal karena folder belum ada, buat dulu:
`mkdir -p logs instance/bukti_bayar static/uploads`.

## 6. Nginx reverse proxy

```bash
sudo cp /opt/rkswatch/deploy/nginx-rkswatch.conf /etc/nginx/sites-available/rkswatch
sudo ln -sf /etc/nginx/sites-available/rkswatch /etc/nginx/sites-enabled/rkswatch
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl restart nginx
sudo systemctl enable nginx
curl -I http://127.0.0.1
```

Tes dari Linux client di Z02: buka `http://192.168.10.10`.

## 7. Opsional — akses dari internet (Cloudflare Tunnel)

```bash
cloudflared tunnel --url http://127.0.0.1:80
```

Setelah mendapat URL `https://...`, ubah `.env`:
`APP_ENV=production`, `SESSION_COOKIE_SECURE=1`, lalu `sudo systemctl restart rkswatch`.

## 8. Memperbarui aplikasi

```bash
cd /opt/rkswatch
git pull
.venv/bin/pip install -r requirements.txt
.venv/bin/flask --app app db upgrade
sudo systemctl restart rkswatch
curl -s http://127.0.0.1:8100/readyz
```

## Perintah berguna

```bash
sudo systemctl status rkswatch               # status aplikasi
sudo journalctl -u rkswatch -n 50 --no-pager # log Gunicorn
sudo tail -n 30 /var/log/nginx/error.log     # log Nginx
tail -f logs/security.log                    # log keamanan (format Wazuh)
sudo nginx -t && sudo systemctl reload nginx
```

Logrotate (opsional):

```bash
sudo cp deploy/logrotate-rkswatch /etc/logrotate.d/rkswatch
# sesuaikan user:group dengan yang menjalankan aplikasi
sudo logrotate -d /etc/logrotate.d/rkswatch
```
