import json
import os
import time

import mysql.connector

cfg = dict(user=os.getenv("DB_USER", "root"), password=os.getenv("DB_PASSWORD", ""),
           host=os.getenv("DB_HOST", "127.0.0.1"), port=int(os.getenv("DB_PORT", "3306")), database="hotel")
c = mysql.connector.connect(**cfg)
cur = c.cursor(dictionary=True)
IX = {
 "tamu": "idx_tamu_nama, uq_tamu_email",
 "reservasi": "idx_res_tamu, idx_res_kamar_tgl, idx_res_status_biaya, idx_res_checkin",
 "pembayaran": "idx_bayar_metode_jumlah, idx_bayar_laporan, idx_bayar_laporan_metode, uq_bayar_reservasi",
}
def ada(tb, daftar):
    cur.execute(f"SHOW INDEX FROM {tb}")
    nama = {r["Key_name"] for r in cur.fetchall()}
    return ", ".join(x.strip() for x in daftar.split(",") if x.strip() in nama)


for tb in list(IX):
    IX[tb] = ada(tb, IX[tb])

Q = {
 "Q1": ("SELECT id_tamu, nama_lengkap, email, alamat FROM tamu {i} WHERE nama_lengkap LIKE 'Budi%' AND alamat LIKE '%Sudirman%'", "tamu"),
 "Q2": ("SELECT id_reservasi, id_tamu, id_kamar, tanggal_checkin, total_biaya, status_reservasi FROM reservasi {i} WHERE total_biaya > 1000000.00 AND status_reservasi = 'Selesai'", "reservasi"),
 "Q3": ("SELECT id_pembayaran, id_reservasi, tanggal_pembayaran, jumlah_bayar, metode_pembayaran FROM pembayaran {i} WHERE metode_pembayaran IN ('Transfer Bank','Poin Reward') AND jumlah_bayar > 500000.00", "pembayaran"),
 "Q4": ("SELECT r.id_reservasi, t.nama_lengkap, r.id_kamar, r.tanggal_checkin, r.total_biaya FROM reservasi r {i} JOIN tamu t ON r.id_tamu = t.id_tamu WHERE r.id_tamu = 4500", "reservasi"),
 "Q5": ("SELECT id_pembayaran, id_reservasi, tanggal_pembayaran, jumlah_bayar, metode_pembayaran FROM pembayaran {i} WHERE id_reservasi BETWEEN 1000 AND 1050", "pembayaran"),
}
def timeit(sql):
    best = 1e9; n = 0
    for _ in range(3):
        t = time.time(); cur.execute(sql); n = len(cur.fetchall()); best = min(best, time.time() - t)
    return round(best * 1000, 1), n
out = {}
for k, (sql, tb) in Q.items():
    row = {}
    for mode in ("tanpa_index", "dengan_index"):
        hint = f"IGNORE INDEX ({IX[tb]})" if mode == "tanpa_index" else ""
        if k == "Q4" and mode == "tanpa_index":
            hint = f"IGNORE INDEX ({IX['reservasi']})"
        q = sql.format(i=hint)
        ms, n = timeit(q)
        cur.execute("EXPLAIN " + q); ex = cur.fetchall()
        e = next((x for x in ex if x["table"] == "r"), ex[0]) if k == "Q4" else ex[0]
        row[mode] = dict(ms=ms, baris=n, type=e["type"], key=e["key"], rows=e["rows"])
    out[k] = row
    for mode in ("tanpa_index", "dengan_index"):
        r = row[mode]
        print(f"{k} {mode:13s} {r['ms']:>9} ms  baris={r['baris']:<8} type={r['type']:<6} key={r['key']}  rows_est={r['rows']}")
json.dump(out, open("uji_index_1juta.json", "w"), indent=1)
