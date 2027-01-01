def test_halaman_tentang_tersedia(client):
    resp = client.get("/tentang")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Tentang RKSWATCH" in html
    assert "toko demo" in html.lower()
    assert "Batam" in html


def test_halaman_bantuan_tersedia(client):
    resp = client.get("/bantuan")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Bantuan" in html
    assert "Cara berbelanja" in html
    assert "/jelajah" in html
