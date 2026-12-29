#!/usr/bin/env bash
source "$(dirname "$0")/common.sh"
FULL=${1:?file full backup}; FIRST=${2:?binlog pertama}; MODE=${3:?position|datetime}; VAL=${4:?nilai}; shift 4 || true
START=$(date +%s)
zcat "$FULL" | mysql "${MYSQL_OPTS[@]}"
T1=$(date +%s); log "RESTORE full selesai dalam $((T1-START))s"
FLAG=--stop-position; [ "$MODE" = datetime ] && FLAG=--stop-datetime
FILES=("$BACKUP_DIR/binlog/$FIRST"); for b in "$@"; do FILES+=("$BACKUP_DIR/binlog/$b"); done
[ -n "${START_POSITION:-}" ] && SP=(--start-position="$START_POSITION") || SP=()
mysqlbinlog "${SP[@]}" "$FLAG=$VAL" "${FILES[@]}" | mysql "${MYSQL_OPTS[@]}"
END=$(date +%s); log "PITR selesai. RTO total=$((END-START))s ($FLAG=$VAL)"
