import argparse
import json
import os
import statistics
import time

import mysql.connector
import psutil

ap = argparse.ArgumentParser()
ap.add_argument("--durasi", type=int, required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()

cfg = dict(user=os.getenv("DB_USER", "root"), password=os.getenv("DB_PASSWORD", ""),
           host=os.getenv("DB_HOST", "127.0.0.1"), port=int(os.getenv("DB_PORT", "3306")), database="hotel")
db = mysql.connector.connect(**cfg)
cur = db.cursor()
NAMA = "('Threads_connected','Max_used_connections','Innodb_row_lock_waits','Threads_running')"


def status():
    cur.execute(f"SHOW GLOBAL STATUS WHERE Variable_name IN {NAMA}")
    return {k: int(v) for k, v in cur.fetchall()}


lock0 = status()["Innodb_row_lock_waits"]
cpu, mem, tc, tr = [], [], [], []
maxused = 0
psutil.cpu_percent(None)
akhir = time.time() + a.durasi
while time.time() < akhir:
    time.sleep(1)
    s = status()
    cpu.append(psutil.cpu_percent(None))
    mem.append(psutil.virtual_memory().percent)
    tc.append(s["Threads_connected"])
    tr.append(s["Threads_running"])
    maxused = s["Max_used_connections"]
    lock = s["Innodb_row_lock_waits"] - lock0

hasil = {
    "threads_connected_max": max(tc or [0]),
    "threads_running_max": max(tr or [0]),
    "max_used_connections": maxused,
    "row_lock_waits": lock if tc else 0,
    "cpu_avg": round(statistics.mean(cpu or [0]), 1),
    "cpu_max": round(max(cpu or [0]), 1),
    "mem_avg": round(statistics.mean(mem or [0]), 1),
}
with open(a.out, "w", encoding="utf-8") as f:
    json.dump(hasil, f, indent=1)
print(json.dumps(hasil))
