# Hasil Uji Aplikasi Web (Bab 4)

- Versi Node.js: v22.16.0
- Versi MySQL: 8.4.3 (InnoDB)
- Akun koneksi backend ke MySQL: `app_hotel` (pool koneksi `POOL_SIZE = 20`)
- Perbaikan & Kustomisasi:
  - Menambahkan `allowPublicKeyRetrieval: true` pada konfigurasi pool `backend/server.js` untuk mendukung autentikasi `caching_sha2_password` MySQL 8.4 melalui TCP lokal.
  - Mengubah tema antarmuka CSS murni pada `frontend/style.css` menggunakan palet warna Navy Hotel, kartu berbayang, header navigasi gelap, serta indikator status hijau/merah.

## Fitur yang Didemokan
1. **Login berbasis role (Gambar 4.2)**: Autentikasi JWT & verifikasi password bcrypt untuk tiga role (`admin`, `resepsionis1`, `manajer1`) dengan pembatasan menu dan tombol aksi sesuai hak akses.
2. **CRUD 2 tabel master (Gambar 4.3)**: Penambahan dan pengelolaan data pada tabel `tamu` (`Tamu #100001`, enkripsi AES nomor telepon) dan tabel `kamar`.
3. **Pencarian, filter, dan paginasi tabel besar (Gambar 4.4)**: Pencarian tamu (`Budi`, `Sudirman`) serta *keyset pagination* pada tabel `reservasi` berisi 1.000.000+ baris tanpa `OFFSET`.
4. **Transaksi multi-tabel ACID (Gambar 4.5)**: Pemesanan kamar (`id_tamu = 77`, `id_kamar = 123`) menjadi reservasi `#1000001` yang mengubah `reservasi`, `pembayaran`, dan `kamar.total_reservasi` dalam satu transaksi (`BEGIN`, `FOR UPDATE`, `COMMIT`), serta penolakan otomatis (`ROLLBACK`) saat dipesan ulang pada tanggal yang bentrok.
5. **Laporan & agregasi (Gambar 4.6)**: Agregasi pendapatan per bulan dan 10 tamu dengan jumlah reservasi terbanyak untuk role `manajer`.
