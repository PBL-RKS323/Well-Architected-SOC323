#!/usr/bin/env sh
set -eu
BASE_URL="${BASE_URL:-http://127.0.0.1:8000}"
python3 - "$BASE_URL" <<'PY'
import json, sys, urllib.request
base = sys.argv[1].rstrip("/")
for path in ("/healthz", "/readyz", "/api/v1/produk?per_page=1"):
    with urllib.request.urlopen(base + path, timeout=10) as response:
        body = response.read()
        assert response.status == 200, (path, response.status)
        json.loads(body)
        print(path, "ok")
PY
