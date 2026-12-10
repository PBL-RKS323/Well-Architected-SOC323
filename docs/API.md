# REST API v1

Base path: `/api/v1`. Respons sukses memakai `{"data": ...}` dan daftar memakai `meta` pagination. Error memakai `{"error": {"code": "...", "message": "...", "details": {...}}}`.

Autentikasi memakai session cookie aplikasi yang sama. Endpoint publik: daftar dan detail produk, daftar dan detail kategori, serta token CSRF. Endpoint lain wajib login. Mutasi berbasis cookie wajib header `X-CSRFToken`; ambil token dari `GET /api/v1/csrf-token` setelah login. Otorisasi role dan kepemilikan data dicek di server.

| Method | Endpoint | Akses | Keterangan |
|---|---|---|---|
| GET | `/csrf-token` | publik | Token CSRF untuk mutasi |
| GET | `/produk?q=&kategori=&merek=&min=&max=&urut=&page=&per_page=` | publik | Daftar produk |
| GET | `/produk/{id}` | publik | Detail produk |
| GET | `/kategori` | publik | Kategori aktif |
| GET | `/kategori/{id}` | publik | Detail kategori |
| POST | `/admin/kategori` | kelola produk | Buat kategori |
| PUT/PATCH | `/admin/kategori/{id}` | kelola produk | Ubah kategori |
| DELETE | `/admin/kategori/{id}` | kelola produk | Hapus kategori tidak terpakai |
| POST | `/admin/produk` | kelola produk | Buat produk JSON |
| PUT/PATCH | `/admin/produk/{id}` | kelola produk | Ubah produk |
| DELETE | `/admin/produk/{id}` | kelola produk | Hapus produk |
| GET | `/keranjang` | pelanggan | Keranjang sendiri |
| POST | `/keranjang` | pelanggan | Tambah item, body `produk_id` dan `jumlah` |
| PATCH | `/keranjang/{id}` | pelanggan | Ubah jumlah, nol menghapus |
| DELETE | `/keranjang/{id}` | pelanggan | Hapus item |
| GET | `/pesanan` | pelanggan | Pesanan sendiri |
| GET | `/pesanan/{kode}` | pelanggan | Detail pesanan sendiri |
| GET/PATCH | `/profil` | login | Profil sendiri |
| GET | `/admin/ringkasan` | panel | Ringkasan admin |
| GET | `/admin/pesanan?status=` | kelola pesanan | Daftar pesanan admin |

Status code: 200 sukses, 201 dibuat, 400 JSON tidak valid, 401 belum login, 403 tidak berizin, 404 tidak ditemukan atau bukan milik pengguna, 409 konflik, 422 validasi gagal.

Contoh mutasi:

```bash
curl -b cookies.txt -H "Content-Type: application/json" -H "X-CSRFToken: <token>" \
  -d '{"produk_id":1,"jumlah":1}' http://127.0.0.1:5000/api/v1/keranjang
```

Jangan menaruh token, cookie, atau kata sandi asli di dokumentasi dan repository.
