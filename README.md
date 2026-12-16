# Sistem Reservasi Hotel - Tugas Besar Sistem Basis Data

Aplikasi web di atas MySQL 8.x (InnoDB) dengan data besar (1.000.000 baris reservasi dan pembayaran),
dilengkapi stress test, backup dan recovery, serta keamanan basis data.

## Struktur repositori

| Folder | Isi |
|---|---|
| `db/` | `schema.sql`, `security.sql` (role, view, trigger audit), `validasi.sql`, `cek_konsistensi.sql`, `reset_demo.sql`, `my.cnf` |
| `generator/` | `generate_data.py` (Python + numpy + Faker + LOAD DATA), `setup.sh` untuk Docker |
| `backend/` | API Node.js (Express + mysql2), seed pengguna, `server.js` |
| `frontend/` | Antarmuka HTML + JS tanpa framework (dilayani oleh backend) |
| `jmeter/` | `rencana.jmx`, `build_jmx.py`, `generate_csv.py`, `run_stress.ps1`, `run_jmeter.sh`, `pantau.py`, `ringkas_jtl.py`, `ringkas_slow.py`, `grafik.py` |
| `loadtest/` | `load_test.py` dan `run_stress.sh` (pembangkit beban pendamping, skenario sama dengan JMeter) |
| `backup/` | full backup, backup binlog, rotasi, PITR, `demo_recovery.sh`, contoh cron dan Task Scheduler |
| `security/` | demo SQL Injection (rentan vs aman), uji hak akses dua arah, `demo_keamanan.sh` |

Langkah eksekusi lengkap untuk Windows ada di `PANDUAN_EKSEKUSI.md`.

## Menjalankan dengan Docker (disarankan)

```bash
cp .env.example .env      # ubah semua nilai rahasia
docker compose up --build
```

Layanan `setup` membuat data 1 juta baris (beberapa menit pada kali pertama), menerapkan `security.sql`,
lalu aplikasi tersedia di http://localhost:3000.

## Menjalankan manual (Windows, Laragon)

Panduan lengkap bertahap ada di `PANDUAN_EKSEKUSI.md`. Ringkasnya:

1. MySQL 8.x dengan `local_infile=ON`, `log_bin=ON`, `binlog_format=ROW` (lihat `db/my.cnf`).
2. `cmd /c "mysql -u root < db\schema.sql"`
3. `pip install -r generator\requirements.txt`, lalu `python generator\generate_data.py` (butuh `HOTEL_AES_KEY`, `DB_USER`, `DB_PASSWORD`).
4. `cmd /c "mysql -u root < db\security.sql"`
5. `cd backend`, `npm install`, `node seed_users.js`, `node server.js`.

Semua kata sandi dan kunci dibaca dari environment variable, tidak ada yang tertulis di kode.

## Environment variable

| Variabel | Dipakai oleh |
|---|---|
| `DB_USER`, `DB_PASSWORD` | backend, generator, skrip uji |
| `DB_ADMIN_PASSWORD` | `backend/seed_users.js` |
| `JWT_SECRET`, `HOTEL_AES_KEY` | backend dan generator |
| `SEED_PW_ADMIN`, `SEED_PW_RESEPSIONIS`, `SEED_PW_MANAJER`, `LOAD_PASSWORD` | `backend/seed_users.js`, `jmeter/generate_csv.py` |
| `PW_RESEP_SARI`, `PW_MANAJER_BUDI`, `PW_MANAJER_SENIOR`, `PW_ADMIN_DBA`, `PW_APP_HOTEL` | `security/uji_hak_akses.py` |

Akun aplikasi: `admin`, `resepsionis1`, `manajer1`, beban uji `mgr001..mgr030` dan `rsp001..rsp060`.
Akun MySQL untuk uji hak akses didefinisikan di `db/security.sql`.

## Fitur utama

- Login berbasis role (JWT, password bcrypt).
- CRUD tabel `tamu` dan `kamar`.
- Pencarian dan filter `reservasi` (1 juta baris) dengan paginasi keyset (tanpa memuat semua baris).
- Transaksi: buat reservasi, catat pembayaran, dan tambah `kamar.total_reservasi` dalam satu transaksi (`BEGIN`, `FOR UPDATE`, `COMMIT`/`ROLLBACK`).
- Laporan pendapatan per bulan dan 10 tamu dengan reservasi terbanyak.

## Arsitektur

```
Browser -> Express (JWT, pool koneksi 20) -> MySQL 8 (InnoDB, binlog ROW)
                                                 |-> /backup (disk lokal) -> offsite
```
