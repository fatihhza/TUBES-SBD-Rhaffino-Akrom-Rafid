import csv
import datetime
import os
import random

import mysql.connector

random.seed(7)
LOAD_PW = os.getenv("LOAD_PASSWORD")
if not LOAD_PW:
    raise SystemExit("Set LOAD_PASSWORD di environment variable.")
OUT = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(OUT, exist_ok=True)
cfg = dict(user=os.getenv("DB_USER", "root"), password=os.getenv("DB_PASSWORD", ""), database="hotel")
if os.getenv("DB_SOCKET"):
    cfg["unix_socket"] = os.getenv("DB_SOCKET")
else:
    cfg["host"] = os.getenv("DB_HOST", "127.0.0.1")
    cfg["port"] = int(os.getenv("DB_PORT", "3306"))
db = mysql.connector.connect(**cfg)
cur = db.cursor()

n_tamu = int(os.getenv("N_TAMU", "100000"))
n_kamar = int(os.getenv("N_KAMAR", "3000"))
n_res = int(os.getenv("N_RES", "1000000"))
n_tulis = int(os.getenv("N_TULIS", "60000"))

with open(f"{OUT}/users_mgr.csv", "w", newline="") as f:
    w = csv.writer(f)
    for i in range(1, 31):
        w.writerow([f"mgr{i:03d}", LOAD_PW])
with open(f"{OUT}/users_rsp.csv", "w", newline="") as f:
    w = csv.writer(f)
    for i in range(1, 61):
        w.writerow([f"rsp{i:03d}", LOAD_PW])
with open(f"{OUT}/users_login.csv", "w", newline="") as f:
    w = csv.writer(f)
    for i in range(1, 31):
        w.writerow([f"mgr{i:03d}", LOAD_PW])
    for i in range(1, 61):
        w.writerow([f"rsp{i:03d}", LOAD_PW])

cur.execute("SELECT DISTINCT SUBSTRING_INDEX(nama_lengkap,' ',1) FROM tamu WHERE id_tamu % 50 = 0 LIMIT 400")
firsts = [r[0] for r in cur.fetchall()]
streets = ["Sudirman", "Thamrin", "Diponegoro", "Ahmad Yani", "Pahlawan", "Merdeka", "Kartini", "Veteran"]
statuses = ["Selesai"] * 6 + ["Dipesan"] * 2 + ["Dibatalkan", "Check-in"]
with open(f"{OUT}/cari.csv", "w", newline="") as f:
    w = csv.writer(f)
    for _ in range(5000):
        w.writerow([random.randint(1000, n_res), random.choice(statuses), random.randint(1, n_tamu),
                    random.choice(firsts), random.choice(streets)])

metode = ["", "", "Transfer Bank", "E-Wallet", "Kartu Kredit", "Tunai", "Poin Reward"]
with open(f"{OUT}/laporan.csv", "w", newline="") as f:
    w = csv.writer(f)
    for _ in range(500):
        w.writerow([random.randint(2022, 2027), random.choice(metode)])

cur.execute("SELECT id_kamar FROM kamar WHERE status_kamar <> 'Perawatan' ORDER BY id_kamar")
kamar_ok = [r[0] for r in cur.fetchall()]
base = datetime.date(2031, 1, 1)
mt = ["Transfer Bank", "E-Wallet", "Kartu Kredit", "Tunai", "Poin Reward"]
with open(f"{OUT}/tulis.csv", "w", newline="") as f:
    w = csv.writer(f)
    for i in range(n_tulis):
        room = kamar_ok[i % len(kamar_ok)]
        ci = base + datetime.timedelta(days=(i // len(kamar_ok)) * 3)
        w.writerow([random.randint(1, n_tamu), room, ci.isoformat(), (ci + datetime.timedelta(days=2)).isoformat(),
                    random.choice(mt)])
print("CSV dibuat di", OUT)
