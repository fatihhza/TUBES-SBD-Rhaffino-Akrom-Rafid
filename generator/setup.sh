#!/usr/bin/env bash
set -euo pipefail
MY=(mysql -h"${DB_HOST:-db}" -P"${DB_PORT:-3306}" -uroot -p"${DB_PASSWORD}")
until "${MY[@]}" -e "SELECT 1" >/dev/null 2>&1; do echo "menunggu MySQL..."; sleep 3; done
COUNT=$("${MY[@]}" -N -e "SELECT COUNT(*) FROM hotel.reservasi" 2>/dev/null || echo 0)
if [ "${COUNT:-0}" -lt 1000000 ]; then
  echo "Mengisi data (butuh beberapa menit)..."
  DB_USER=root python generator/generate_data.py
else
  echo "Data sudah ada ($COUNT reservasi), generator dilewati."
fi
"${MY[@]}" < db/security.sql
[ -n "${APP_DB_PASSWORD:-}" ] && "${MY[@]}" -e "ALTER USER 'app_hotel'@'%' IDENTIFIED BY '${APP_DB_PASSWORD}'"
echo "Setup selesai."
