# Stress test dengan Apache JMeter (mode CLI)

Prasyarat: JMeter 5.6.x dan Java 17 ada di PATH, aplikasi berjalan di port 3000, `pip install mysql-connector-python psutil`.

1. `$env:LOAD_PASSWORD = "<password akun beban uji>"` lalu `python generate_csv.py` (membuat folder `data/` dari database Anda).
2. Semua tahap sekaligus: `.\run_stress.ps1`
   Satu tahap: `.\run_stress.ps1 -Stages "stress_50:50:120"`
   Dengan slow log: `.\run_stress.ps1 -SlowLog "C:\hotel\slow.log"`
3. Ringkasan angka: `python ringkas_jtl.py hasil` (tambahkan `--detail` untuk rincian per request).
4. Dashboard HTML: `hasil\<tahap>\laporan\index.html`.

Komposisi thread: login 10%, pencarian 55%, laporan 15%, tulis 20%. Think time acak 500-1500 ms.
Ubah rencana lewat `build_jmx.py` agar `rencana.jmx` tetap konsisten.
