# Hasil Uji Keamanan Basis Data (Bab 7)

- Versi MySQL: 8.4.3 (InnoDB)
- Versi Node.js: v22.16.0
- Versi Python: 3.13.3

## 1. Keluaran Pengujian Hak Akses Dua Arah (`s03` — `security/uji_hak_akses.py`)

```text
 1. [resep_sari] SELECT id_tamu, nama_lengkap, alamat, email FROM tamu LIMIT 3
    diharapkan: berhasil  hasil: berhasil  berhasil (3 baris)
 2. [resep_sari] SELECT nomor_telepon FROM tamu LIMIT 1
    diharapkan: ditolak   hasil: ditolak   ERROR 1143: SELECT command denied to user 'resep_sari'@'localhost' for column 'nomor_telepon' in table 'tamu'
 3. [resep_sari] UPDATE kamar SET status_kamar='Tersedia' WHERE id_kamar=-1
    diharapkan: berhasil  hasil: berhasil  berhasil (0 baris)
 4. [resep_sari] UPDATE kamar SET harga_per_malam=1 WHERE id_kamar=-1
    diharapkan: ditolak   hasil: ditolak   ERROR 1143: UPDATE command denied to user 'resep_sari'@'localhost' for column 'harga_per_malam' in table 'kamar'
 5. [resep_sari] DELETE FROM reservasi WHERE id_reservasi=-1
    diharapkan: ditolak   hasil: ditolak   ERROR 1142: DELETE command denied to user 'resep_sari'@'localhost' for table 'reservasi'
 6. [manajer_budi] SELECT * FROM v_pendapatan_bulanan ORDER BY bulan DESC LIMIT 3
    diharapkan: berhasil  hasil: berhasil  berhasil (3 baris)
 7. [manajer_budi] SELECT * FROM v_tamu_publik LIMIT 3
    diharapkan: berhasil  hasil: berhasil  berhasil (3 baris)
 8. [manajer_budi] SELECT * FROM tamu LIMIT 1
    diharapkan: ditolak   hasil: ditolak   ERROR 1142: SELECT command denied to user 'manajer_budi'@'localhost' for table 'tamu'
 9. [manajer_budi] INSERT INTO kamar (nomor_kamar,tipe_kamar,harga_per_malam) VALUES ('Z-9999','Standard',1000)
    diharapkan: ditolak   hasil: ditolak   ERROR 1142: INSERT command denied to user 'manajer_budi'@'localhost' for table 'kamar'
10. [manajer_budi] SELECT * FROM log_audit LIMIT 1
    diharapkan: ditolak   hasil: ditolak   ERROR 1142: SELECT command denied to user 'manajer_budi'@'localhost' for table 'log_audit'
11. [manajer_senior] GRANT SELECT ON hotel.v_pendapatan_bulanan TO 'resep_sari'@'%'
    diharapkan: berhasil  hasil: berhasil  berhasil (0 baris)
12. [manajer_budi] GRANT SELECT ON hotel.v_pendapatan_bulanan TO 'resep_sari'@'%'
    diharapkan: ditolak   hasil: ditolak   ERROR 1142: GRANT command denied to user 'manajer_budi'@'localhost' for table 'v_pendapatan_bulanan'
13. [admin_dba] SELECT COUNT(*) FROM log_audit
    diharapkan: berhasil  hasil: berhasil  berhasil (1 baris)
14. [app_hotel] DROP TABLE log_audit
    diharapkan: ditolak   hasil: ditolak   ERROR 1142: DROP command denied to user 'app_hotel'@'localhost' for table 'log_audit'
15. [app_hotel] CREATE USER 'penyusup'@'%' IDENTIFIED BY 'x'
    diharapkan: ditolak   hasil: ditolak   ERROR 1227: Access denied; you need (at least one of) the CREATE USER privilege(s) for this operation
16. [app_hotel] SELECT username, role FROM pengguna LIMIT 2
    diharapkan: berhasil  hasil: berhasil  berhasil (2 baris)
```

## 2. Hasil Uji SQL Injection (`s07` vs `s08` — `security/sqli_demo.js`)

### Versi Rentan (`/vuln/tamu` — `s07`, Gambar 7.5)
Query digabung langsung dengan string sehingga payload `zzz' UNION SELECT id_pengguna, username, password_hash FROM pengguna -- ` berhasil menembus filter dan membocorkan kredensial tabel `pengguna`:

```text
--- permintaan normal ---
SQL dieksekusi: SELECT id_tamu, nama_lengkap, alamat FROM tamu WHERE nama_lengkap LIKE 'Budi%' LIMIT 5
{"id_tamu":8518,"nama_lengkap":"Budi Adriansyah","alamat":"Jl. Ahmad Yani No. 107, Surabaya"}
{"id_tamu":41729,"nama_lengkap":"Budi Adriansyah","alamat":"Jl. Basuki Rahmat No. 153, Malang"}
{"id_tamu":64674,"nama_lengkap":"Budi Andriani","alamat":"Jl. Braga No. 221, Surabaya"}
{"id_tamu":82734,"nama_lengkap":"Budi Anggriawan","alamat":"Jl. Malioboro No. 236, Malang"}
--- serangan UNION ---
SQL dieksekusi: SELECT id_tamu, nama_lengkap, alamat FROM tamu WHERE nama_lengkap LIKE 'zzz' UNION SELECT id_pengguna, username, password_hash FROM pengguna -- %' LIMIT 5
{"id_tamu":1,"nama_lengkap":"admin","alamat":"$2a$10$rTeSQp0xL3I5lAxtAfiDB.2SZriN2XGgFlBGSYYGT5ID3Zbyrreom"}
{"id_tamu":2,"nama_lengkap":"resepsionis1","alamat":"$2a$10$JpXSJ8wZmOQ..LRt8FgW5e1KmYlWOCaRXq.xWHZKVIdQpduYnFFwq"}
{"id_tamu":3,"nama_lengkap":"manajer1","alamat":"$2a$10$jrPhgkQQixE0exMJBXwK1O2xIXZ5zDrTrtDQ6jckSCHV913rPulou"}
{"id_tamu":4,"nama_lengkap":"mgr001","alamat":"$2a$10$LzTZPf4n2qYjdUKzJEpYwOJ057SzrIe2Q3JFiYL7eftfAPTSgLuaS"}
```

### Versi Aman (`/aman/tamu` — `s08`, Gambar 7.6)
Menggunakan validasi input regex di backend serta *prepared statement* (`pool.execute` dengan placeholder `?`), sehingga payload serangan ditolak dan tanda kutip yang lolos validasi tetap diperlakukan murni sebagai data literal:

```text
--- serangan yang sama ---
{"error":"Input nama tidak valid"}
--- lolos validasi, tapi tetap diperlakukan sebagai data ---
{"sql":"SELECT id_tamu, nama_lengkap, alamat FROM tamu WHERE nama_lengkap LIKE ? LIMIT 5","rows":[]}
--- permintaan normal ---
{"sql":"SELECT id_tamu, nama_lengkap, alamat FROM tamu WHERE nama_lengkap LIKE ? LIMIT 5","rows":[{"id_tamu":8518,"nama_lengkap":"Budi Adriansyah","alamat":"Jl. Ahmad Yani No. 107, Surabaya"},{"id_tam
```
