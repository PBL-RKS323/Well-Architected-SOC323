#!/usr/bin/env sh
set -eu
# Rollback kode ke commit yang diberikan operator. Tidak menghapus branch dan tidak rewrite history.
TARGET="${1:-}"
if [ -z "$TARGET" ]; then
  echo "Pemakaian: scripts/rollback.sh <commit-atau-tag>" >&2
  exit 1
fi
git rev-parse --verify "$TARGET^{commit}" >/dev/null
echo "Target rollback terverifikasi: $TARGET"
echo "Jalankan di server setelah backup: git checkout $TARGET && .venv/bin/pip install -r requirements.txt && .venv/bin/flask db upgrade"
echo "Restart service dilakukan operator setelah smoke test siap."
