USE hotel;
INSERT INTO reservasi (id_tamu, id_kamar, tanggal_checkin, tanggal_checkout, total_biaya, status_reservasi)
WITH RECURSIVE n AS (SELECT 1 AS i UNION ALL SELECT i + 1 FROM n WHERE i < 300)
SELECT 1000 + i, i, '2032-05-01', '2032-05-03', 2 * k.harga_per_malam, 'Dipesan' FROM n JOIN kamar k ON k.id_kamar = n.i;
INSERT INTO pembayaran (id_reservasi, tanggal_pembayaran, jumlah_bayar, metode_pembayaran, status_pembayaran)
SELECT id_reservasi, NOW(), total_biaya, 'Transfer Bank', 'Lunas' FROM reservasi WHERE tanggal_checkin = '2032-05-01';
UPDATE kamar k SET total_reservasi = total_reservasi + 1 WHERE id_kamar <= 300;
