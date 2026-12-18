USE hotel;
SELECT COUNT(*) AS reservasi_baru FROM reservasi WHERE id_reservasi > 1000000;
SELECT COUNT(*) AS pembayaran_baru FROM pembayaran WHERE id_pembayaran > 1000000;
SELECT 'reservasi baru tanpa pembayaran' AS pemeriksaan, COUNT(*) AS jumlah FROM reservasi r LEFT JOIN pembayaran p ON p.id_reservasi = r.id_reservasi WHERE r.id_reservasi > 1000000 AND p.id_pembayaran IS NULL
UNION ALL SELECT 'pembayaran baru dengan jumlah_bayar <> total_biaya', COUNT(*) FROM pembayaran p JOIN reservasi r ON r.id_reservasi = p.id_reservasi WHERE p.id_pembayaran > 1000000 AND p.jumlah_bayar <> r.total_biaya
UNION ALL SELECT 'reservasi baru bentrok dengan reservasi lain', COUNT(*) FROM reservasi a JOIN reservasi b ON b.id_kamar = a.id_kamar AND b.id_reservasi <> a.id_reservasi AND b.status_reservasi <> 'Dibatalkan' AND a.tanggal_checkin < b.tanggal_checkout AND b.tanggal_checkin < a.tanggal_checkout WHERE a.id_reservasi > 1000000 AND a.status_reservasi <> 'Dibatalkan'
UNION ALL SELECT 'kamar dengan total_reservasi tidak sama dengan COUNT(reservasi)', COUNT(*) FROM kamar k WHERE k.total_reservasi <> (SELECT COUNT(*) FROM reservasi r WHERE r.id_kamar = k.id_kamar)
UNION ALL SELECT 'log_audit INSERT reservasi - reservasi baru (harus 0)', (SELECT COUNT(*) FROM log_audit WHERE tabel = 'reservasi' AND aksi = 'INSERT') - (SELECT COUNT(*) FROM reservasi WHERE id_reservasi > 1000000);
