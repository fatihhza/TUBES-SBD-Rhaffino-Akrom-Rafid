#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
HOSTOPT=(); [ -n "${DB_HOST:-}" ] && HOSTOPT=(-h "$DB_HOST")
ROOTSQL() { mysql "${HOSTOPT[@]}" -u root "$@"; }
BUDI() { MYSQL_PWD="${PW_MANAJER_BUDI:?isi PW_MANAJER_BUDI}" mysql "${HOSTOPT[@]}" -u manajer_budi "$@"; }
APP=${APP_URL:-http://127.0.0.1:3000}
SQLI=${SQLI_URL:-http://127.0.0.1:3100}
JSON_RAPI='let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{const d=JSON.parse(s);console.log("SQL dieksekusi:",d.sql);(d.rows||[]).slice(0,4).forEach(r=>console.log(JSON.stringify(r)));if(d.error)console.log("error:",d.error)})'

case "${1:-}" in
  s01)
    grep -E '^(CREATE ROLE|GRANT|CREATE USER|SET DEFAULT)' db/security.sql | sed -E "s/IDENTIFIED BY '[^']*'/IDENTIFIED BY '********'/"
    ;;
  s02)
    ROOTSQL -t -e "SHOW GRANTS FOR 'r_resepsionis'; SHOW GRANTS FOR 'r_manajer'; SHOW GRANTS FOR 'manajer_senior'@'%'; SHOW GRANTS FOR 'app_hotel'@'%';" | cut -c1-150
    ;;
  s03)
    python security/uji_hak_akses.py
    ;;
  s04)
    echo '--- SEBELUM REVOKE (manajer_budi) ---'
    BUDI -t -e 'SELECT COUNT(*) AS jumlah_pembayaran FROM hotel.pembayaran'
    ROOTSQL -e "REVOKE SELECT ON hotel.pembayaran FROM 'r_manajer'" && echo '>>> REVOKE SELECT ON hotel.pembayaran FROM r_manajer'
    echo '--- SESUDAH REVOKE ---'
    BUDI -t -e 'SELECT COUNT(*) AS jumlah_pembayaran FROM hotel.pembayaran' 2>&1
    ROOTSQL -e "GRANT SELECT ON hotel.pembayaran TO 'r_manajer'" && echo '>>> hak dikembalikan: GRANT SELECT ON hotel.pembayaran TO r_manajer'
    ;;
  s05)
    ROOTSQL -t -e "SHOW CREATE VIEW hotel.v_tamu_publik\\G" | sed -n '1,6p' | cut -c1-140
    echo '--- manajer_budi: tabel tamu langsung ---'
    BUDI -e 'SELECT * FROM hotel.tamu LIMIT 1' 2>&1
    echo '--- manajer_budi: lewat view ---'
    BUDI -t -e 'SELECT * FROM hotel.v_tamu_publik LIMIT 3'
    ;;
  s06)
    ROOTSQL -t -e "SELECT id_tamu, nama_lengkap, HEX(nomor_telepon) AS telepon_terenkripsi FROM hotel.tamu LIMIT 3; SET SESSION block_encryption_mode='aes-256-cbc'; SELECT id_tamu, CAST(AES_DECRYPT(nomor_telepon, UNHEX(SHA2('${HOTEL_AES_KEY:?isi HOTEL_AES_KEY}',256)), telepon_iv) AS CHAR) AS telepon_didekripsi FROM hotel.tamu LIMIT 3; SELECT username, role, password_hash FROM hotel.pengguna LIMIT 3;"
    ;;
  s07)
    echo '--- permintaan normal ---'
    curl -s -G "$SQLI/vuln/tamu" --data-urlencode 'nama=Budi' | node -e "$JSON_RAPI"
    echo '--- serangan UNION ---'
    curl -s -G "$SQLI/vuln/tamu" --data-urlencode "nama=zzz' UNION SELECT id_pengguna, username, password_hash FROM pengguna -- " | node -e "$JSON_RAPI"
    ;;
  s08)
    echo '--- serangan yang sama ---'
    curl -s -G "$SQLI/aman/tamu" --data-urlencode "nama=zzz' UNION SELECT id_pengguna, username, password_hash FROM pengguna -- "
    echo
    echo '--- lolos validasi, tapi tetap diperlakukan sebagai data ---'
    curl -s -G "$SQLI/aman/tamu" --data-urlencode "nama=Budi' -- "
    echo
    echo '--- permintaan normal ---'
    curl -s -G "$SQLI/aman/tamu" --data-urlencode 'nama=Budi' | cut -c1-200
    ;;
  s09)
    BODY="{\"username\":\"resepsionis1\",\"password\":\"${SEED_PW_RESEPSIONIS:?isi SEED_PW_RESEPSIONIS}\"}"
    TOK=$(curl -s -X POST "$APP/api/login" -H 'content-type: application/json' -d "$BODY" | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>console.log(JSON.parse(s).token))')
    R=$(curl -s -X POST "$APP/api/reservasi" -H "authorization: Bearer $TOK" -H 'content-type: application/json' -d '{"id_tamu":9,"id_kamar":15,"tanggal_checkin":"2033-03-01","tanggal_checkout":"2033-03-04","metode_pembayaran":"Tunai"}')
    echo "POST /api/reservasi -> $R"
    ID=$(echo "$R" | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>console.log(JSON.parse(s).id_reservasi))')
    echo -n 'PATCH batal -> '
    curl -s -X PATCH "$APP/api/reservasi/$ID/status" -H "authorization: Bearer $TOK" -H 'content-type: application/json' -d '{"status_reservasi":"Dibatalkan"}'
    echo
    ROOTSQL -e "UPDATE hotel.reservasi SET total_biaya = total_biaya + 1000 WHERE id_reservasi=$ID"
    ROOTSQL -t -e "SELECT id_log, waktu, pelaku, tabel, aksi, id_baris, data_lama, data_baru FROM hotel.log_audit ORDER BY id_log DESC LIMIT 6" | cut -c1-210
    ;;
  *)
    echo "Pakai: bash security/demo_keamanan.sh s01|s02|s03|s04|s05|s06|s07|s08|s09"
    exit 1
    ;;
esac
