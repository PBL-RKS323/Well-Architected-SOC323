def test_healthz_dan_readyz(client):
    health = client.get("/healthz")
    assert health.status_code == 200
    assert health.get_json() == {"status": "ok"}
    ready = client.get("/readyz")
    assert ready.status_code == 200
    assert ready.get_json() == {"status": "ready"}


def test_api_404_json(client):
    resp = client.get("/api/v1/tidak-ada")
    assert resp.status_code == 404
    assert resp.get_json()["error"]["code"] == "not_found"
