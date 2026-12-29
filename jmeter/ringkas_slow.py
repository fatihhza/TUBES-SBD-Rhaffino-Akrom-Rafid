import collections
import re
import sys


def normal(sql):
    sql = re.sub(r"'[^']*'", "'S'", sql)
    sql = re.sub(r"\b\d+\b", "N", sql)
    return re.sub(r"\s+", " ", sql).strip()[:160]


def main():
    path = sys.argv[1]
    top = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    data = collections.defaultdict(list)
    waktu, buf = None, []
    with open(path, encoding="utf-8", errors="replace") as f:
        for ln in f:
            if ln.startswith("# Query_time:"):
                if waktu is not None and buf:
                    data[normal(" ".join(buf))].append(waktu)
                waktu = float(ln.split()[2])
                buf = []
            elif ln.startswith("#") or ln.startswith("SET timestamp") or ln.startswith("use "):
                continue
            elif waktu is not None:
                buf.append(ln.strip())
    if waktu is not None and buf:
        data[normal(" ".join(buf))].append(waktu)
    urut = sorted(data.items(), key=lambda kv: sum(kv[1]), reverse=True)[:top]
    print(f"Total entri: {sum(len(v) for v in data.values())}")
    for q, v in urut:
        print(f"Count: {len(v)}  Avg: {sum(v)/len(v):.2f}s  Max: {max(v):.2f}s  Total: {sum(v):.2f}s")
        print(f"  {q}\n")


if __name__ == "__main__":
    main()
