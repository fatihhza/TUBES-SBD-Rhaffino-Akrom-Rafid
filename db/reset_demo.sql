USE hotel;
SET @app_user = 'reset_demo';
DELETE FROM pembayaran WHERE id_reservasi > 1000000;
DELETE FROM reservasi WHERE id_reservasi > 1000000;
ALTER TABLE reservasi AUTO_INCREMENT = 1000001;
ALTER TABLE pembayaran AUTO_INCREMENT = 1000001;
UPDATE kamar k SET total_reservasi = (SELECT COUNT(*) FROM reservasi r WHERE r.id_kamar = k.id_kamar);
TRUNCATE TABLE log_audit;
SELECT (SELECT COUNT(*) FROM reservasi) AS reservasi, (SELECT COUNT(*) FROM pembayaran) AS pembayaran;
