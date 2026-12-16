import json
import os
import sys

import mysql.connector
from mysql.connector import Error

SOCK = os.getenv("DB_SOCKET")
HOST = os.getenv("DB_HOST", "127.0.0.1")
ROOT = dict(user="root", password=os.getenv("DB_ROOT_PASSWORD", ""))
ACC = {u: os.getenv("PW_" + u.upper()) for u in ("resep_sari", "manajer_budi", "manajer_senior", "admin_dba", "app_hotel")}
if not all(ACC.values()):
    sys.exit("Isi environment variable PW_RESEP_SARI, PW_MANAJER_BUDI, PW_MANAJER_SENIOR, PW_ADMIN_DBA, PW_APP_HOTEL.")


def connect(user, pw):
    cfg = dict(user=user, password=pw, database="hotel", autocommit=False)
    if SOCK:
        cfg["unix_socket"] = SOCK
    else:
        cfg["host"] = HOST
    return mysql.connector.connect(**cfg)


def run(user, sql, expect):
    try:
        c = connect(user, ACC[user])
        cur = c.cursor()
        cur.execute(sql)
        try:
            rows = cur.fetchall()
            res = f"berhasil ({len(rows)} baris)"
        except Error:
            res = f"berhasil ({cur.rowcount} baris terpengaruh)"
        c.rollback()
        c.close()
        return ("berhasil", res)
    except Error as e:
        return ("ditolak", f"ERROR {e.errno}: {e.msg}")


TESTS = [
    ("resep_sari", "SELECT id_tamu, nama_lengkap, alamat, email FROM tamu LIMIT 3", "berhasil"),
    ("resep_sari", "SELECT nomor_telepon FROM tamu LIMIT 1", "ditolak"),
    ("resep_sari", "UPDATE kamar SET status_kamar='Tersedia' WHERE id_kamar=-1", "berhasil"),
    ("resep_sari", "UPDATE kamar SET harga_per_malam=1 WHERE id_kamar=-1", "ditolak"),
    ("resep_sari", "DELETE FROM reservasi WHERE id_reservasi=-1", "ditolak"),
    ("manajer_budi", "SELECT * FROM v_pendapatan_bulanan ORDER BY bulan DESC LIMIT 3", "berhasil"),
    ("manajer_budi", "SELECT * FROM v_tamu_publik LIMIT 3", "berhasil"),
    ("manajer_budi", "SELECT * FROM tamu LIMIT 1", "ditolak"),
    ("manajer_budi", "INSERT INTO kamar (nomor_kamar,tipe_kamar,harga_per_malam) VALUES ('Z-9999','Standard',1000)", "ditolak"),
    ("manajer_budi", "SELECT * FROM log_audit LIMIT 1", "ditolak"),
    ("manajer_senior", "GRANT SELECT ON hotel.v_pendapatan_bulanan TO 'resep_sari'@'%'", "berhasil"),
    ("manajer_budi", "GRANT SELECT ON hotel.v_pendapatan_bulanan TO 'resep_sari'@'%'", "ditolak"),
    ("admin_dba", "SELECT COUNT(*) FROM log_audit", "berhasil"),
    ("app_hotel", "DROP TABLE log_audit", "ditolak"),
    ("app_hotel", "CREATE USER 'penyusup'@'%' IDENTIFIED BY 'x'", "ditolak"),
    ("app_hotel", "SELECT username, role FROM pengguna LIMIT 2", "berhasil"),
]


def main():
    out = []
    for i, (u, sql, exp) in enumerate(TESTS, 1):
        st, msg = run(u, sql, exp)
        out.append(dict(no=i, akun=u, sql=sql, diharapkan=exp, hasil=st, pesan=msg, sesuai=(st == exp)))
        print(f"{i:>2}. [{u}] {sql}\n    diharapkan: {exp:9} hasil: {st:9} {msg}")
    json.dump(out, open(os.getenv("OUT_JSON", "evidence/uji_hak_akses.json"), "w"), indent=1, ensure_ascii=False)
    sys.exit(0 if all(o["sesuai"] for o in out) else 1)


if __name__ == "__main__":
    main()
