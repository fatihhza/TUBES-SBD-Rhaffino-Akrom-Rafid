#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
source backup/common.sh
set +e +o pipefail
STATE="$BACKUP_DIR/log"

snap() {
  mysql "${MYSQL_OPTS[@]}" -t -e "USE hotel; SELECT 'tamu' tabel, COUNT(*) jumlah FROM tamu UNION ALL SELECT 'kamar', COUNT(*) FROM kamar UNION ALL SELECT 'reservasi', COUNT(*) FROM reservasi UNION ALL SELECT 'pembayaran', COUNT(*) FROM pembayaran; CHECKSUM TABLE tamu, kamar, reservasi, pembayaran;"
}

case "${1:-}" in
  awal)
    snap
    ;;
  full)
    time backup/backup_full.sh
    ls -lh "$BACKUP_DIR/full"
    ;;
  binlog)
    mysql "${MYSQL_OPTS[@]}" -t -e "SHOW VARIABLES WHERE Variable_name IN ('log_bin','binlog_format','server_id','binlog_expire_logs_seconds'); SHOW BINARY LOGS;"
    ;;
  tambah)
    mysql "${MYSQL_OPTS[@]}" < db/data_tambahan_demo.sql
    mysql "${MYSQL_OPTS[@]}" -t -e "SELECT COUNT(*) AS reservasi_baru_ditambahkan FROM hotel.reservasi WHERE tanggal_checkin='2032-05-01'"
    backup/backup_binlog.sh
    ls -l "$BACKUP_DIR/binlog"
    ;;
  sebelum)
    snap | tee "$STATE/snap_sebelum.txt"
    ;;
  bencana)
    echo "waktu: $(date '+%F %T')"
    mysql "${MYSQL_OPTS[@]}" -t -e "SHOW BINARY LOG STATUS"
    mysql "${MYSQL_OPTS[@]}" -N -e "SHOW BINARY LOG STATUS" | cut -f1,2 > "$STATE/stop_pos.txt"
    mysql "${MYSQL_OPTS[@]}" -e "DROP TABLE hotel.pembayaran"
    mysql "${MYSQL_OPTS[@]}" -e "SELECT COUNT(*) FROM hotel.pembayaran" 2>&1 | head -3
    backup/backup_binlog.sh
    ;;
  pulih)
    FULL=$(ls -t "$BACKUP_DIR"/full/*.sql.gz | head -1)
    STOP_FILE=$(cut -f1 "$STATE/stop_pos.txt"); STOP_POS=$(cut -f2 "$STATE/stop_pos.txt")
    read -r SF SP < <(zcat "$FULL" | head -40 | grep -m1 "_LOG_POS" | sed -E "s/.*(MASTER|SOURCE)_LOG_FILE='([^']*)', *(MASTER|SOURCE)_LOG_POS=([0-9]+).*/\2 \4/")
    echo "full=$FULL awal=$SF:$SP stop=$STOP_FILE:$STOP_POS"
    EXTRA=()
    for f in $(ls "$BACKUP_DIR/binlog" | sort); do
      if [[ "$f" > "$SF" && ( "$f" < "$STOP_FILE" || "$f" == "$STOP_FILE" ) ]]; then EXTRA+=("$f"); fi
    done
    date '+mulai: %F %T'
    START_POSITION="$SP" backup/restore_pitr.sh "$FULL" "$SF" position "$STOP_POS" "${EXTRA[@]}"
    date '+selesai: %F %T'
    ;;
  sesudah)
    snap | tee "$STATE/snap_sesudah.txt"
    ;;
  banding)
    diff "$STATE/snap_sebelum.txt" "$STATE/snap_sesudah.txt" && echo "COUNT dan CHECKSUM sebelum bencana = sesudah recovery: SAMA"
    ;;
  rotasi)
    for d in "$BACKUP_DIR" ${OFFSITE_DIR:+"$OFFSITE_DIR"}; do
      mkdir -p "$d/full" "$d/binlog"
      touch -d "40 days ago" "$d/full/hotel_full_lama_40hari.sql.gz"
      touch -d "35 days ago" "$d/full/hotel_full_lama_35hari.sql.gz"
      touch -d "20 days ago" "$d/binlog/mysql-bin.contoh_lama"
    done
    cat backup/crontab.example
    echo
    echo '--- sebelum rotasi ---'
    ls -l --time-style=+%F "$BACKUP_DIR/full" | awk 'NR>1{print $6, $7}'
    backup/rotate.sh
    echo '--- sesudah rotasi ---'
    ls -l --time-style=+%F "$BACKUP_DIR/full" | awk 'NR>1{print $6, $7}'
    ls "${OFFSITE_DIR:-$BACKUP_DIR}/full"
    ;;
  *)
    echo "Pakai: bash backup/demo_recovery.sh awal|full|binlog|tambah|sebelum|bencana|pulih|sesudah|banding|rotasi"
    exit 1
    ;;
esac
