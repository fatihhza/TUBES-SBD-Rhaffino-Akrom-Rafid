import csv
import json
import math
import pathlib
import sys

SETUP_PREFIX = "Login (setup"


def persentil(nilai, p):
    if not nilai:
        return 0
    urut = sorted(nilai)
    k = max(0, math.ceil(p / 100 * len(urut)) - 1)
    return urut[k]


def skenario(nama):
    if nama.startswith("POST /api/login"):
        return "Login"
    if nama.startswith("POST /api/reservasi"):
        return "Tulis"
    if nama.startswith("GET /api/laporan"):
        return "Laporan"
    return "Pencarian"


def baca(path):
    waktu, label, ok = [], [], []
    mulai, akhir = None, None
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["label"].startswith(SETUP_PREFIX):
                continue
            ts, el = int(r["timeStamp"]), int(r["elapsed"])
            mulai = ts if mulai is None else min(mulai, ts)
            akhir = ts + el if akhir is None else max(akhir, ts + el)
            waktu.append(el)
            label.append(r["label"])
            ok.append(r["success"].lower() == "true")
    return waktu, label, ok, mulai, akhir


def ringkas(waktu, ok, mulai, akhir):
    n = len(waktu)
    durasi = max((akhir - mulai) / 1000, 0.001) if n else 0.001
    gagal = sum(1 for x in ok if not x)
    return {
        "sampel": n,
        "rps": round(n / durasi, 2),
        "rata2_ms": round(sum(waktu) / n, 1) if n else 0,
        "median_ms": persentil(waktu, 50),
        "p95_ms": persentil(waktu, 95),
        "p99_ms": persentil(waktu, 99),
        "maks_ms": max(waktu) if waktu else 0,
        "error_persen": round(100 * gagal / n, 2) if n else 0,
    }


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "hasil")
    detail = "--detail" in sys.argv
    baris = []
    for d in sorted(root.iterdir()):
        jtl = d / "hasil.jtl"
        if not jtl.exists():
            continue
        waktu, label, ok, mulai, akhir = baca(jtl)
        total = ringkas(waktu, ok, mulai, akhir)
        total["tahap"] = d.name
        digit = "".join(ch for ch in d.name.split("_")[-1] if ch.isdigit())
        total["thread"] = digit
        total["lulus"] = "Ya" if total["p95_ms"] < 2000 and total["error_persen"] < 1 else "Tidak"
        mj = d / "mysql.json"
        m = json.loads(mj.read_text(encoding="utf-8")) if mj.exists() else {}
        for k in ("threads_connected_max", "max_used_connections", "row_lock_waits", "cpu_avg", "cpu_max", "mem_avg"):
            total[k] = m.get(k, "")
        baris.append(total)
        if detail:
            print(f"[{d.name}] per skenario: skenario | rps | rata2 | median | p95 | p99 | error%")
            for sk in ("Login", "Pencarian", "Laporan", "Tulis"):
                idx = [i for i, x in enumerate(label) if skenario(x) == sk]
                if not idx:
                    continue
                sub = ringkas([waktu[i] for i in idx], [ok[i] for i in idx], mulai, akhir)
                print(f"  {sk} | {sub['rps']} | {sub['rata2_ms']} | {sub['median_ms']} | {sub['p95_ms']} | {sub['p99_ms']} | {sub['error_persen']}")
            for nm in sorted(set(label)):
                idx = [i for i, x in enumerate(label) if x == nm]
                sub = ringkas([waktu[i] for i in idx], [ok[i] for i in idx], mulai, akhir)
                print(f"  request {nm} | n={sub['sampel']} | rata2={sub['rata2_ms']} | p95={sub['p95_ms']} | error={sub['error_persen']}%")
    kolom = ["tahap", "thread", "sampel", "rps", "rata2_ms", "median_ms", "p95_ms", "p99_ms", "maks_ms", "error_persen", "lulus",
             "threads_connected_max", "max_used_connections", "row_lock_waits", "cpu_avg", "cpu_max", "mem_avg"]
    print(" | ".join(kolom))
    for b in baris:
        print(" | ".join(str(b[k]) for k in kolom))
    with open(root / "ringkasan.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=kolom)
        w.writeheader()
        w.writerows(baris)
    print("Tersimpan:", root / "ringkasan.csv")


if __name__ == "__main__":
    main()
