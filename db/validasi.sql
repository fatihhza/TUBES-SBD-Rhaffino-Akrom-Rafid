USE hotel;
SELECT 'tamu' tabel, COUNT(*) jumlah FROM tamu UNION ALL SELECT 'kamar', COUNT(*) FROM kamar UNION ALL SELECT 'reservasi', COUNT(*) FROM reservasi UNION ALL SELECT 'pembayaran', COUNT(*) FROM pembayaran;
SELECT TABLE_NAME, TABLE_ROWS, DATA_LENGTH, INDEX_LENGTH FROM information_schema.TABLES WHERE TABLE_SCHEMA='hotel' AND TABLE_NAME IN ('tamu','kamar','reservasi','pembayaran');
SELECT 'orphan reservasi->tamu' cek, COUNT(*) FROM reservasi r LEFT JOIN tamu t ON t.id_tamu=r.id_tamu WHERE t.id_tamu IS NULL
UNION ALL SELECT 'orphan reservasi->kamar', COUNT(*) FROM reservasi r LEFT JOIN kamar k ON k.id_kamar=r.id_kamar WHERE k.id_kamar IS NULL
UNION ALL SELECT 'orphan pembayaran->reservasi', COUNT(*) FROM pembayaran p LEFT JOIN reservasi r ON r.id_reservasi=p.id_reservasi WHERE r.id_reservasi IS NULL
UNION ALL SELECT 'reservasi tanpa pembayaran', COUNT(*) FROM reservasi r LEFT JOIN pembayaran p ON p.id_reservasi=r.id_reservasi WHERE p.id_pembayaran IS NULL;
SELECT 'reservasi bentrok (kamar sama, non-batal)' cek, COUNT(*) FROM reservasi a JOIN reservasi b ON a.id_kamar=b.id_kamar AND a.id_reservasi<b.id_reservasi AND a.tanggal_checkin<b.tanggal_checkout AND b.tanggal_checkin<a.tanggal_checkout WHERE a.id_kamar<=100 AND a.status_reservasi<>'Dibatalkan' AND b.status_reservasi<>'Dibatalkan';
SELECT status_reservasi, COUNT(*) jumlah, ROUND(100*COUNT(*)/1000000,1) persen FROM reservasi GROUP BY status_reservasi ORDER BY jumlah DESC;
SELECT metode_pembayaran, COUNT(*) jumlah, ROUND(100*COUNT(*)/1000000,1) persen FROM pembayaran GROUP BY metode_pembayaran ORDER BY jumlah DESC;
SELECT tipe_kamar, COUNT(DISTINCT k.id_kamar) jml_kamar, COUNT(*) jml_reservasi FROM reservasi r JOIN kamar k USING(id_kamar) GROUP BY tipe_kamar ORDER BY jml_reservasi DESC;
SELECT id_tamu, COUNT(*) jml_reservasi FROM reservasi GROUP BY id_tamu ORDER BY jml_reservasi DESC LIMIT 5;
SELECT MIN(c) min_per_tamu, MAX(c) max_per_tamu, ROUND(AVG(c),1) rata2 FROM (SELECT COUNT(*) c FROM reservasi GROUP BY id_tamu) x;
SELECT 'jumlah_bayar<>total (Lunas)' cek, COUNT(*) FROM pembayaran p JOIN reservasi r USING(id_reservasi) WHERE p.status_pembayaran='Lunas' AND p.jumlah_bayar<>r.total_biaya;
SELECT 'kamar.total_reservasi salah' cek, COUNT(*) FROM kamar k WHERE total_reservasi <> (SELECT COUNT(*) FROM reservasi r WHERE r.id_kamar=k.id_kamar);
SELECT id_tamu, nama_lengkap, HEX(nomor_telepon) telp_terenkripsi FROM tamu LIMIT 3;
