#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
: "${BINLOG_DIR:=/var/lib/mysql}"
mysql "${MYSQL_OPTS[@]}" -e "FLUSH BINARY LOGS"
ACTIVE=$(mysql "${MYSQL_OPTS[@]}" -N -e "SHOW BINARY LOG STATUS" | cut -f1)
COUNT=0
for f in "$BINLOG_DIR"/${BINLOG_BASENAME:-mysql-bin}.[0-9]*; do
  b=$(basename "$f"); [ "$b" = "$ACTIVE" ] && continue
  if [ ! -f "$BACKUP_DIR/binlog/$b" ]; then cp -p "$f" "$BACKUP_DIR/binlog/$b"; COUNT=$((COUNT+1))
    [ -n "${OFFSITE_DIR:-}" ] && { mkdir -p "$OFFSITE_DIR/binlog"; cp -p "$f" "$OFFSITE_DIR/binlog/$b"; }; fi
done
log "BINLOG disalin=$COUNT aktif=$ACTIVE"
