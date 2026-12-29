#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
STAMP=$(date +%Y%m%d_%H%M%S)
FILE="$BACKUP_DIR/full/${DB_NAME}_full_${STAMP}.sql.gz"
START=$(date +%s)
mysqldump "${MYSQLDUMP_OPTS[@]}" --single-transaction --routines --triggers --events --source-data=2 \
  --set-gtid-purged=OFF --databases "$DB_NAME" | gzip -1 > "$FILE"
END=$(date +%s)
sha256sum "$FILE" > "$FILE.sha256"
log "FULL selesai file=$FILE ukuran=$(du -h "$FILE" | cut -f1) durasi=$((END-START))s"
{ zcat "$FILE" | head -40 | grep -m1 "CHANGE MASTER\|CHANGE REPLICATION" || true; } | sed "s/^/$(date '+%F %T') posisi binlog: /" | tee -a "$BACKUP_DIR/log/backup.log"
if [ -n "${OFFSITE_DIR:-}" ]; then
  mkdir -p "$OFFSITE_DIR/full"; cp "$FILE" "$FILE.sha256" "$OFFSITE_DIR/full/"; log "FULL disalin ke offsite $OFFSITE_DIR/full"
fi
