import csv
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def baca(path):
    with open(path, newline="", encoding="utf-8") as f:
        return sorted(
            [r for r in csv.DictReader(f) if r["thread"]],
            key=lambda r: int(r["thread"]),
        )


def main():
    awal = baca(sys.argv[1])
    akhir = baca(sys.argv[2]) if len(sys.argv) > 2 else []
    for nama, kunci, judul, satuan in (
        ("grafik_respons.png", "p95_ms", "Waktu respons p95 terhadap jumlah thread", "p95 (ms)"),
        ("grafik_throughput.png", "rps", "Throughput terhadap jumlah thread", "request per detik"),
    ):
        plt.figure(figsize=(7, 4))
        plt.plot([int(r["thread"]) for r in awal], [float(r[kunci]) for r in awal], marker="o", color="#000000", label="Sebelum perbaikan")
        if akhir:
            plt.plot([int(r["thread"]) for r in akhir], [float(r[kunci]) for r in akhir], marker="s", linestyle="--", color="#1f77b4", label="Sesudah perbaikan")
        if kunci == "p95_ms":
            plt.axhline(2000, color="#d62728", linewidth=1, linestyle=":", label="Batas lulus 2000 ms")
        plt.xlabel("Jumlah thread")
        plt.ylabel(satuan)
        plt.title(judul)
        plt.grid(alpha=0.3)
        plt.legend()
        plt.tight_layout()
        plt.savefig(nama, dpi=150)
        plt.close()
        print("Tersimpan:", nama)


if __name__ == "__main__":
    main()
