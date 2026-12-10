#!/usr/bin/env sh
set -eu
# Backup database PostgreSQL bila DATABASE_URL tersedia, atau salin file SQLite lokal.
# Script tidak mencetak isi DATABASE_URL.
OUT_DIR="${BACKUP_DIR:-backups}"
mkdir -p "$OUT_DIR"
STAMP="$(date +%Y%m%d-%H%M%S)"
if [ -n "${DATABASE_URL:-}" ] && command -v pg_dump >/dev/null 2>&1; then
  pg_dump "$DATABASE_URL" > "$OUT_DIR/database-$STAMP.sql"
  echo "$OUT_DIR/database-$STAMP.sql"
elif [ -n "${SQLITE_FILE:-}" ] && [ -f "$SQLITE_FILE" ]; then
  cp "$SQLITE_FILE" "$OUT_DIR/database-$STAMP.sqlite3"
  echo "$OUT_DIR/database-$STAMP.sqlite3"
else
  echo "Backup gagal: isi DATABASE_URL dan pasang pg_dump, atau isi SQLITE_FILE." >&2
  exit 1
fi
