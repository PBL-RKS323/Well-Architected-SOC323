#!/usr/bin/env sh
set -eu
# Restore hanya dari file yang diberikan operator. Script tidak mencetak kredensial.
FILE="${1:-}"
if [ -z "$FILE" ] || [ ! -f "$FILE" ]; then
  echo "Pemakaian: scripts/restore.sh <file-backup>" >&2
  exit 1
fi
case "$FILE" in
  *.sql)
    if [ -z "${DATABASE_URL:-}" ] || ! command -v psql >/dev/null 2>&1; then
      echo "Restore PostgreSQL butuh DATABASE_URL dan psql." >&2; exit 1
    fi
    psql "$DATABASE_URL" < "$FILE"
    ;;
  *.sqlite3)
    if [ -z "${SQLITE_FILE:-}" ]; then
      echo "Restore SQLite butuh SQLITE_FILE tujuan." >&2; exit 1
    fi
    cp "$FILE" "$SQLITE_FILE"
    ;;
  *) echo "Format backup tidak dikenal." >&2; exit 1 ;;
esac
echo "Restore selesai."
