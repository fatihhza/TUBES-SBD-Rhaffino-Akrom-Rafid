import csv
import json
import os
import sys
import tempfile
import time
from datetime import date

import mysql.connector
import numpy as np
from faker import Faker

SEED = int(os.getenv("SEED", "2026"))
N_TAMU = int(os.getenv("N_TAMU", "100000"))
N_KAMAR = int(os.getenv("N_KAMAR", "3000"))
N_RES = int(os.getenv("N_RES", "1000000"))
TODAY = date.fromisoformat(os.getenv("TODAY", date.today().isoformat()))
OUT = os.getenv("OUT_DIR", os.path.join(tempfile.gettempdir(), "hotel_csv"))
AES_KEY = os.getenv("HOTEL_AES_KEY")
LOG_PATH = os.getenv("LOG_PATH", "generator_log.json")

if not AES_KEY:
    sys.exit("Set HOTEL_AES_KEY (kunci enkripsi nomor telepon) di environment variable.")

rng = np.random.default_rng(SEED)
fake = Faker("id_ID")
Faker.seed(SEED)
os.makedirs(OUT, exist_ok=True)
log = {}


def conn():
    cfg = dict(
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database="hotel",
        allow_local_infile=True,
        autocommit=True,
    )
    sock = os.getenv("DB_SOCKET")
    if sock:
        cfg["unix_socket"] = sock
    else:
        cfg["host"] = os.getenv("DB_HOST", "127.0.0.1")
        cfg["port"] = int(os.getenv("DB_PORT", "3306"))
    return mysql.connector.connect(**cfg)


def timed(name):
    class T:
        def __enter__(self):
            self.t = time.time()
            return self

        def __exit__(self, *a):
            log[name] = round(time.time() - self.t, 2)
            print(f"[{name}] {log[name]} detik", flush=True)

    return T()


def load_csv(cur, path, table, cols):
    cur.execute("SET foreign_key_checks=0, unique_checks=0")
    cur.execute(
        f"LOAD DATA LOCAL INFILE '{path.replace(chr(92), '/')}' INTO TABLE {table} "
        f"FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '\"' LINES TERMINATED BY '\\n' ({cols})"
    )
    cur.execute("SET foreign_key_checks=1, unique_checks=1")


def gen_tamu():
    firsts = list({fake.first_name() for _ in range(6000)})
    lasts = list({fake.last_name() for _ in range(6000)})
    streets = ["Sudirman", "Thamrin", "Gatot Subroto", "Diponegoro", "Ahmad Yani", "Pahlawan",
               "Merdeka", "Kartini", "Veteran", "Cendrawasih", "Mawar", "Melati", "Pemuda",
               "Raya Darmo", "Basuki Rahmat", "Dr. Soetomo", "Gajah Mada", "Hayam Wuruk",
               "Imam Bonjol", "Kenanga", "Anggrek", "Kebon Jeruk", "Braga", "Malioboro"]
    cities = ["Surabaya", "Jakarta", "Bandung", "Semarang", "Yogyakarta", "Malang", "Medan",
              "Makassar", "Denpasar", "Palembang", "Balikpapan", "Sidoarjo", "Bekasi", "Depok"]
    city_p = np.array([18, 22, 10, 8, 6, 7, 5, 4, 5, 3, 3, 4, 3, 2], dtype=float)
    city_p /= city_p.sum()
    fi = rng.integers(0, len(firsts), N_TAMU)
    la = rng.integers(0, len(lasts), N_TAMU)
    si = rng.integers(0, len(streets), N_TAMU)
    ci = rng.choice(len(cities), N_TAMU, p=city_p)
    no = rng.integers(1, 250, N_TAMU)
    pref = rng.choice(["0812", "0813", "0821", "0852", "0857", "0878", "0895", "0896"], N_TAMU)
    tail = rng.integers(0, 10**7, N_TAMU)
    daftar = np.datetime64("2021-06-01") + rng.integers(0, 1700, N_TAMU)
    poin = (rng.pareto(1.6, N_TAMU) * 120).astype(int)
    doms = rng.choice(["gmail.com", "yahoo.co.id", "outlook.com", "telkomuniversity.ac.id", "mail.com"],
                      N_TAMU, p=[.55, .2, .12, .08, .05])
    with open(f"{OUT}/tamu.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        for i in range(N_TAMU):
            nama = f"{firsts[fi[i]]} {lasts[la[i]]}"
            slug = "".join(ch for ch in nama.lower() if ch.isalnum())
            w.writerow([i + 1, nama, f"Jl. {streets[si[i]]} No. {no[i]}, {cities[ci[i]]}",
                        f"{pref[i]}{tail[i]:07d}", "", f"{slug}{i + 1}@{doms[i]}",
                        str(daftar[i]), poin[i]])


def gen_kamar():
    tipe = ["Standard", "Superior", "Deluxe", "Suite", "Presidential"]
    p = np.array([.45, .25, .18, .10, .02])
    base = np.array([450_000, 650_000, 900_000, 1_800_000, 5_000_000])
    t = rng.choice(5, N_KAMAR, p=p)
    gedung = "ABCDE"
    per_g = N_KAMAR // 5
    rows = []
    for i in range(N_KAMAR):
        g = gedung[i // per_g if i // per_g < 5 else 4]
        k = i % per_g
        lantai, no = k // 50 + 1, k % 50 + 1
        harga = base[t[i]] * (1 + 0.012 * lantai) * rng.uniform(0.92, 1.12)
        harga = int(round(harga / 5000) * 5000)
        rows.append([i + 1, f"{g}-{lantai:02d}{no:02d}", tipe[t[i]], harga, "Tersedia", 0])
    with open(f"{OUT}/kamar.csv", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    return t, np.array([r[3] for r in rows], dtype=np.int64)


def gen_reservasi(tipe_idx, harga):
    pop = np.array([1.0, 1.15, 1.0, 0.7, 0.35])[tipe_idx] * rng.lognormal(0, 0.3, N_KAMAR)
    pop /= pop.sum()
    cnt = rng.multinomial(N_RES, pop)
    cap = 620
    for _ in range(50):
        over = np.maximum(cnt - cap, 0).sum()
        if over == 0:
            break
        cnt = np.minimum(cnt, cap)
        room = np.where(cnt < cap)[0]
        np.add.at(cnt, rng.choice(room, over), 1)
    window = (date(2027, 12, 31) - date(2022, 1, 1)).days
    nights_v = np.array([1, 2, 3, 4, 5, 6, 7, 10, 14])
    nights_p = np.array([.22, .28, .20, .12, .07, .04, .03, .03, .01])
    ids_room, starts, nights = [], [], []
    for r in range(N_KAMAR):
        n = int(cnt[r])
        if n == 0:
            continue
        d = rng.choice(nights_v, n, p=nights_p)
        slack = window - int(d.sum())
        g = rng.exponential(1.0, n)
        gaps = np.floor(g / g.sum() * slack * 0.97).astype(int)
        lead = int(rng.integers(0, max(1, slack - int(gaps.sum()))))
        st = lead + np.concatenate(([0], np.cumsum(d[:-1] + gaps[:-1])))
        ids_room.append(np.full(n, r + 1))
        starts.append(st)
        nights.append(d)
    room = np.concatenate(ids_room)
    st = np.concatenate(starts)
    nt = np.concatenate(nights)
    base = np.datetime64("2022-01-01")
    checkin = base + st
    checkout = checkin + nt
    today64 = np.datetime64(TODAY.isoformat())
    lead_days = np.minimum(rng.exponential(18, len(st)).astype(int), 120)
    created = checkin - lead_days
    created = np.minimum(created, today64)
    created_dt = created.astype("datetime64[s]") + rng.integers(0, 86400, len(st)).astype("timedelta64[s]")
    order = np.argsort(created_dt, kind="stable")
    room, checkin, checkout, nt, created_dt = (a[order] for a in (room, checkin, checkout, nt, created_dt))

    w = rng.lognormal(0, 1.15, N_TAMU)
    w /= w.sum()
    tamu = rng.choice(N_TAMU, len(room), p=w) + 1

    past = checkout <= today64
    ongoing = (checkin <= today64) & (checkout > today64)
    u = rng.random(len(room))
    status = np.full(len(room), "Dipesan", dtype="<U12")
    status[past] = np.where(u[past] < 0.91, "Selesai", "Dibatalkan")
    status[ongoing] = "Check-in"
    fut = ~past & ~ongoing
    status[fut] = np.where(u[fut] < 0.95, "Dipesan", "Dibatalkan")
    total = harga[room - 1] * nt
    n = len(room)
    rid = np.arange(1, n + 1)
    with open(f"{OUT}/reservasi.csv", "w", newline="") as f:
        w_ = csv.writer(f, lineterminator="\n")
        ci, co = checkin.astype(str), checkout.astype(str)
        cr = np.datetime_as_string(created_dt, unit="s")
        for i in range(n):
            w_.writerow([rid[i], tamu[i], room[i], ci[i], co[i], f"{total[i]}.00", status[i],
                         cr[i].replace("T", " ")])
    metode = rng.choice(["Transfer Bank", "E-Wallet", "Kartu Kredit", "Tunai", "Poin Reward"], n,
                        p=[.38, .24, .22, .12, .04])
    u2 = rng.random(n)
    pay = np.full(n, "Lunas", dtype="<U10")
    m_sel = (status == "Selesai")
    pay[m_sel] = "Lunas"
    m_in = (status == "Check-in")
    pay[m_in] = np.where(u2[m_in] < 0.9, "Lunas", "Menunggu")
    m_dp = (status == "Dipesan")
    pay[m_dp] = np.where(u2[m_dp] < 0.6, "Lunas", "Menunggu")
    m_ca = (status == "Dibatalkan")
    pay[m_ca] = np.where(u2[m_ca] < 0.55, "Refund", np.where(u2[m_ca] < 0.8, "Gagal", "Menunggu"))
    jumlah = np.where(np.isin(pay, ["Lunas", "Refund"]), total, 0)
    delay = rng.integers(0, 172800, n).astype("timedelta64[s]")
    paid_at = np.datetime_as_string(created_dt + delay, unit="s")
    with open(f"{OUT}/pembayaran.csv", "w", newline="") as f:
        w_ = csv.writer(f, lineterminator="\n")
        for i in range(n):
            w_.writerow([rid[i], rid[i], paid_at[i].replace("T", " "), f"{jumlah[i]}.00", metode[i], pay[i]])
    return n


def main():
    c = conn()
    cur = c.cursor()
    cur.execute("SET GLOBAL local_infile=1")
    cur.execute("SET foreign_key_checks=0")
    for tb in ("pembayaran", "reservasi", "tamu", "kamar"):
        cur.execute(f"TRUNCATE TABLE {tb}")
    cur.execute("SET foreign_key_checks=1")
    with timed("generate_csv_tamu"):
        gen_tamu()
    with timed("generate_csv_kamar"):
        t, harga = gen_kamar()
    with timed("generate_csv_reservasi_pembayaran"):
        n = gen_reservasi(t, harga)
    with timed("load_kamar"):
        load_csv(cur, f"{OUT}/kamar.csv", "kamar",
                 "id_kamar,nomor_kamar,tipe_kamar,harga_per_malam,status_kamar,total_reservasi")
    with timed("load_tamu"):
        load_csv(cur, f"{OUT}/tamu.csv", "tamu",
                 "id_tamu,nama_lengkap,alamat,nomor_telepon,telepon_iv,email,tanggal_daftar,poin_reward")
    with timed("enkripsi_telepon_tamu"):
        cur.execute("SET SESSION block_encryption_mode='aes-256-cbc'")
        cur.execute("SET @k = UNHEX(SHA2(%s,256))", (AES_KEY,))
        cur.execute("UPDATE tamu SET telepon_iv=RANDOM_BYTES(16), nomor_telepon=AES_ENCRYPT(nomor_telepon,@k,telepon_iv)")
    with timed("load_reservasi"):
        load_csv(cur, f"{OUT}/reservasi.csv", "reservasi",
                 "id_reservasi,id_tamu,id_kamar,tanggal_checkin,tanggal_checkout,total_biaya,status_reservasi,dibuat_pada")
    with timed("load_pembayaran"):
        load_csv(cur, f"{OUT}/pembayaran.csv", "pembayaran",
                 "id_pembayaran,id_reservasi,tanggal_pembayaran,jumlah_bayar,metode_pembayaran,status_pembayaran")
    with timed("sinkron_kamar"):
        cur.execute("UPDATE kamar k JOIN (SELECT id_kamar, COUNT(*) c FROM reservasi GROUP BY id_kamar) r "
                    "ON r.id_kamar=k.id_kamar SET k.total_reservasi=r.c")
        cur.execute("UPDATE kamar k SET status_kamar='Terisi' WHERE EXISTS "
                    "(SELECT 1 FROM reservasi r WHERE r.id_kamar=k.id_kamar AND r.status_reservasi='Check-in')")
        cur.execute("UPDATE kamar SET status_kamar='Perawatan' WHERE status_kamar='Tersedia' AND MOD(id_kamar,29)=0")
    with timed("analyze_table"):
        for tb in ("tamu", "kamar", "reservasi", "pembayaran"):
            cur.execute(f"ANALYZE TABLE {tb}")
            cur.fetchall()
    total = sum(v for k, v in log.items())
    log["total_detik"] = round(total, 2)
    log["rows_reservasi"] = n
    with open(LOG_PATH, "w") as f:
        json.dump(log, f, indent=2)
    print(json.dumps(log, indent=2))


if __name__ == "__main__":
    main()
