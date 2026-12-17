#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
for base in "$BACKUP_DIR" ${OFFSITE_DIR:+"$OFFSITE_DIR"}; do
  [ -d "$base/full" ] && find "$base/full" -type f -mtime +"${KEEP_FULL_DAYS:-28}" -print -delete | sed "s/^/$(date '+%F %T') ROTASI hapus /" | tee -a "$BACKUP_DIR/log/backup.log"
  [ -d "$base/binlog" ] && find "$base/binlog" -type f -mtime +"${KEEP_BINLOG_DAYS:-14}" -print -delete | sed "s/^/$(date '+%F %T') ROTASI hapus /" | tee -a "$BACKUP_DIR/log/backup.log"
done
log "ROTASI selesai"
