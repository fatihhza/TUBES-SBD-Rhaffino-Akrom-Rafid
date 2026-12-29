#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ -f "$HERE/backup.env" ] && source "$HERE/backup.env"
: "${BACKUP_DIR:?BACKUP_DIR belum diisi}"; : "${DB_NAME:=hotel}"
MYSQL_DEFAULTS_FILE="${MYSQL_DEFAULTS_FILE:-}"
MYSQL_OPTS=(); MYSQLDUMP_OPTS=(); MYSQLBINLOG_OPTS=()
[ -n "$MYSQL_DEFAULTS_FILE" ] && MYSQL_OPTS=(--defaults-extra-file="$MYSQL_DEFAULTS_FILE") && MYSQLDUMP_OPTS=("${MYSQL_OPTS[@]}")
[ -n "${MYSQL_SOCKET:-}" ] && MYSQL_OPTS+=(-S "$MYSQL_SOCKET") && MYSQLDUMP_OPTS+=(-S "$MYSQL_SOCKET")
mkdir -p "$BACKUP_DIR/full" "$BACKUP_DIR/binlog" "$BACKUP_DIR/log"
log() { echo "$(date '+%F %T') $*" | tee -a "$BACKUP_DIR/log/backup.log"; }
